from django.http import Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Case as DBCase, When, Value, IntegerField, Q

from .forms import CaseForm, UserProfileForm
from .models import Case, ActivityLog, UserRegistration



@login_required
def department_dashboard(request):
    return render(request, 'departmentdashboard.html', {
        'request': request,
    })


@login_required
def closed_cases_dashboard(request):
    """Display all closed cases grouped by department"""
    all_closed_cases = Case.objects.filter(status='closed', deleted_at__isnull=True).order_by('-created_at')
    
    # Search functionality
    q = request.GET.get('q')
    if q:
        all_closed_cases = all_closed_cases.filter(case_no__icontains=q)
    
    # Group cases by department
    closed_by_dept = {
        'hr': all_closed_cases.filter(office='hr'),
        'regional': all_closed_cases.filter(office='regional'),
        'planning': all_closed_cases.filter(office='planning'),
    }
    
    # Get stats
    total_closed = Case.objects.filter(status='closed', deleted_at__isnull=True).count()
    
    return render(request, 'closed_cases_dashboard.html', {
        'closed_by_dept': closed_by_dept,
        'total_closed': total_closed,
        'request': request,
    })


def login_view(request):
    if request.method == 'POST':

        user = authenticate(
            request,
            username=request.POST['username'],
            password=request.POST['password']
        )

        if user:
            login(request, user)
            return redirect('dashboard')

        return render(request, 'login.html', {'error': 'Invalid credentials'})

    return render(request, 'login.html')



def logout_view(request):
    logout(request)
    return redirect('login')


def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        name = request.POST.get('name')
        email = request.POST.get('email')
        role = request.POST.get('role')
        password = request.POST.get('password')
        
        # Check if username is already taken
        if User.objects.filter(username=username).exists():
            return render(request, 'login.html', {
                'register_error': 'Username already taken. Please choose a different username.'
            })
        
        # Check if username is already registered
        if UserRegistration.objects.filter(username=username).exists():
            return render(request, 'login.html', {
                'register_error': 'Username is already registered. Please choose a different username.'
            })
        
        # Check if user already exists
        if User.objects.filter(email=email).exists():
            return render(request, 'login.html', {
                'register_error': 'Email already registered. Please login or use a different email.'
            })
        
        # Check if registration already exists
        if UserRegistration.objects.filter(email=email).exists():
            return render(request, 'login.html', {
                'register_error': 'You have already registered. Please wait for admin approval.'
            })
        
        # Create a pending registration
        try:
            UserRegistration.objects.create(
                username=username,
                name=name,
                email=email,
                role=role,
                password=password,  # Store plain password
                status='pending'
            )
            return render(request, 'login.html', {
                'success': 'Registration successful! Your account is pending admin approval. You will be able to login once approved.'
            })
        except Exception as e:
            return render(request, 'login.html', {
                'register_error': f'Registration failed: {str(e)}'
            })
    
    return render(request, 'login.html')


@login_required
def pending_registrations(request):
    # Only superusers can approve registrations
    if not request.user.is_superuser:
        return redirect('dashboard')
    
    registrations = UserRegistration.objects.filter(status='pending').order_by('-created_at')
    approved = UserRegistration.objects.filter(status='approved').order_by('-approved_at')
    rejected = UserRegistration.objects.filter(status='rejected').order_by('-approved_at')
    
    return render(request, 'pending_registrations.html', {
        'registrations': registrations,
        'approved': approved,
        'rejected': rejected,
        'request': request,
    })


@login_required
def approve_registration(request, id):
    # Only superusers can approve registrations
    if not request.user.is_superuser:
        return redirect('dashboard')
    
    registration = get_object_or_404(UserRegistration, id=id)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'approve':
            # Create Django user with the username from registration
            try:
                user = User.objects.create_user(
                    username=registration.username,
                    email=registration.email,
                    password=registration.password,  # Plain password - create_user will hash it
                    first_name=registration.name.split()[0] if registration.name else '',
                    last_name=' '.join(registration.name.split()[1:]) if len(registration.name.split()) > 1 else ''
                )
                
                # Set admin/superuser status based on registration role
                if registration.role == 'admin':
                    user.is_superuser = True
                    user.is_staff = True
                
                # Always save to ensure all changes are persisted
                user.save()
                
                # Mark registration as approved
                registration.status = 'approved'
                registration.approved_by = request.user
                registration.approved_at = timezone.now()
                registration.save()
                
                role_display = 'Admin' if registration.role == 'admin' else 'User'
                messages.success(request, f'User {registration.name} approved as {role_display}! Username: {registration.username}')
            except Exception as e:
                messages.error(request, f'Error approving user: {str(e)}')
            
        elif action == 'reject':
            reason = request.POST.get('rejection_reason', '')
            registration.status = 'rejected'
            registration.approved_by = request.user
            registration.approved_at = timezone.now()
            registration.rejection_reason = reason
            registration.save()
            
            messages.info(request, f'Registration for {registration.name} has been rejected.')
    
    return redirect('pending_registrations')



@login_required
def dashboard(request):
    all_cases = Case.objects.filter(deleted_at__isnull=True)

    q = request.GET.get('q')
    if q:
        all_cases = all_cases.filter(case_no__icontains=q)

    status_filter = request.GET.get('status')
    if status_filter:
        all_cases = all_cases.filter(status=status_filter)

    priority_filter = request.GET.get('priority')
    if priority_filter:
        all_cases = all_cases.filter(priority=priority_filter)

    date_submission_filter = request.GET.get('date_submission')
    if date_submission_filter:
        all_cases = all_cases.filter(date_submission=date_submission_filter)

    # Sort by priority (high first), then by status (non-closed first), then by date
    priority_order = DBCase(
        When(priority='high', then=Value(1)),
        When(priority='medium', then=Value(2)),
        When(priority='low', then=Value(3)),
        default=Value(4),
        output_field=IntegerField()
    )
    
    status_order = DBCase(
        When(status='closed', then=Value(2)),
        default=Value(1),
        output_field=IntegerField()
    )
    
    # For Priority Case table: exclude closed cases, show only pending and ongoing
    cases = all_cases.exclude(status='closed').annotate(
        priority_sort=priority_order,
        status_sort=status_order
    ).order_by('priority_sort', 'status_sort', '-date_received')

    activities = ActivityLog.objects.order_by('-created_at')[:5]
    
    # Get cases with near deadlines (2-5 days) - exclude closed cases
    near_deadline_cases = [case for case in all_cases if case.deadline_is_near and case.status != 'closed']
    
    # Get stats for dashboard
    total_cases = all_cases.count()
    pending_cases = all_cases.filter(status='pending').count()
    high_priority_cases = all_cases.filter(priority='high').count()
    closed_cases_count = all_cases.filter(status='closed').count()
    ongoing_cases = all_cases.filter(status='ongoing').count()

    return render(request, 'dashboard.html', {
        'cases': cases,
        'activities': activities,
        'request': request,
        'total_cases': total_cases,
        'pending_cases': pending_cases,
        'high_priority_cases': high_priority_cases,
        'closed_cases': closed_cases_count,
        'ongoing_cases': ongoing_cases,
        'near_deadline_cases': near_deadline_cases,
    })



@login_required
def create_case(request):
    # Only superusers can create cases
    if not request.user.is_superuser:
        messages.error(request, 'You do not have permission to create cases.')
        return redirect('dashboard')

    if request.method == 'POST':
        case_form = CaseForm(request.POST)

        if case_form.is_valid():
            case = case_form.save()

            ActivityLog.objects.create(
                action="Case Created",
                case=case
            )
            messages.success(request, 'Case created successfully.')

            return redirect('dashboard')

    else:
        case_form = CaseForm()

    return render(request, 'create_case.html', {
        'case_form': case_form,
        'request': request,
    })



@login_required
def update_case(request, id):

    case = get_object_or_404(Case, id=id)

    if request.method == 'POST':
        case_form = CaseForm(request.POST, instance=case)

        if case_form.is_valid():
            case = case_form.save()

            ActivityLog.objects.create(
                action="Case Updated",
                case=case
            )
            messages.success(request, 'Case updated successfully.')

            return redirect('dashboard')

    else:
        case_form = CaseForm(instance=case)

    return render(request, 'update_case.html', {
        'case_form': case_form,
        'case': case,
        'request': request,
    })



@login_required
def delete_case(request, id):
    # Only superusers can delete cases
    if not request.user.is_superuser:
        messages.error(request, 'You do not have permission to delete cases.')
        return redirect('dashboard')

    case = get_object_or_404(Case, id=id)

    ActivityLog.objects.create(
        action="Case Deleted",
        case=case
    )

    case.deleted_at = timezone.now()
    case.save()
    messages.success(request, 'Case deleted successfully.')

    return redirect('dashboard')


@login_required
def office_cases(request, office):
    office = office.lower()
    choices = dict(Case.OFFICE_CHOICES)
    if office not in choices:
        raise Http404("Office not found")

    # Get cases for this office
    # Check if office is in the primary office field OR in the comma-separated offices field
    cases = Case.objects.filter(
        Q(office=office) | Q(offices__contains=office)
    ).filter(
        deleted_at__isnull=True
    ).order_by('-created_at')
    
    # Filter by status if provided (e.g., from closed cases dashboard)
    status_filter = request.GET.get('status')
    if status_filter:
        cases = cases.filter(status=status_filter)
    else:
        # Only exclude closed cases when no status filter is applied (regular department dashboard)
        cases = cases.exclude(status='closed')
    
    # Search functionality
    q = request.GET.get('q')
    if q:
        cases = cases.filter(
            Q(case_no__icontains=q) |
            Q(complainant__icontains=q) |
            Q(respondent_name__icontains=q) |
            Q(nature_offense__icontains=q)
        )

    return render(request, 'office_cases.html', {
        'cases': cases,
        'office_label': choices[office],
        'office_code': office,
        'request': request,
    })


@login_required
def case_detail(request, id):
    case = get_object_or_404(Case, id=id)
    is_closed = case.status == 'closed'
    return render(request, 'case_detail.html', {
        'case': case,
        'is_closed': is_closed,
        'request': request,
    })


@login_required
def deleted_cases(request):
    # Only superusers can view deleted cases
    if not request.user.is_superuser:
        messages.error(request, 'You do not have permission to view deleted cases.')
        return redirect('dashboard')
    
    deleted_cases_list = Case.objects.filter(deleted_at__isnull=False).order_by('-deleted_at')
    
    return render(request, 'deleted_cases.html', {
        'deleted_cases': deleted_cases_list,
        'request': request,
    })


@login_required
def restore_case(request, id):
    # Only superusers can restore cases
    if not request.user.is_superuser:
        messages.error(request, 'You do not have permission to restore cases.')
        return redirect('dashboard')
    
    case = get_object_or_404(Case, id=id)
    
    case.deleted_at = None
    case.save()
    
    ActivityLog.objects.create(
        action="Case Restored",
        case=case
    )
    
    messages.success(request, 'Case restored successfully.')
    return redirect('deleted_cases')


@login_required
def user_profile(request):
    """Display user profile information"""
    return render(request, 'user_profile.html', {
        'user': request.user,
        'request': request,
    })


@login_required
def edit_user_profile(request):
    """Edit user profile information including username and password"""
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            current_password = form.cleaned_data.get('current_password')
            new_password = form.cleaned_data.get('new_password')
            
            # Validate current password if needed
            if current_password or new_password:
                if not request.user.check_password(current_password):
                    messages.error(request, 'Current password is incorrect.')
                    return render(request, 'edit_user_profile.html', {
                        'form': form,
                        'request': request,
                    })
            
            # Update user info
            user = form.save(commit=False)
            
            # Update password if new password is provided
            if new_password:
                user.set_password(new_password)
                messages.info(request, 'You will need to log in again with your new password.')
            
            user.save()
            messages.success(request, 'Your profile has been updated successfully!')
            
            # If password was changed, log user out for security
            if new_password:
                logout(request)
                return redirect('login')
            
            return redirect('user_profile')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = UserProfileForm(instance=request.user)
    
    return render(request, 'edit_user_profile.html', {
        'form': form,
        'request': request,
    })
