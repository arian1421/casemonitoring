from django.db.models import Q
from django.db.models import Q
from django.http import Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test

from .forms import CaseForm
from .models import Case, ActivityLog


def is_admin(user):
    return user.is_authenticated and user.groups.filter(name='Admin').exists()


def is_enduser(user):
    return user.is_authenticated and user.groups.filter(name='EndUser').exists()



@login_required
def department_dashboard(request):
    return render(request, 'departmentdashboard.html', {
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



@login_required
def dashboard(request):

    cases = Case.objects.filter(is_deleted=False).order_by('-created_at')

    q = request.GET.get('q')
    if q:
        cases = cases.filter(case_no__icontains=q)

    status = request.GET.get('status')
    if status:
        cases = cases.filter(status=status)

    priority = request.GET.get('priority')
    if priority:
        cases = cases.filter(priority=priority)

    office = request.GET.get('office')
    if office:
        if office == 'all':
            cases = cases.filter(office='all')
        else:
            cases = cases.filter(Q(office=office) | Q(office='all'))

    date_submission = request.GET.get('date_submission')
    if date_submission:
        cases = cases.filter(date_submission=date_submission)

    activities = ActivityLog.objects.order_by('-created_at')[:5]
    
    # Get stats for dashboard
    all_cases = Case.objects.filter(is_deleted=False)
    total_cases = all_cases.count()
    pending_cases = all_cases.filter(status='pending').count()
    high_priority_cases = all_cases.filter(priority='high').count()
    closed_cases = all_cases.filter(status='closed').count()
    ongoing_cases = all_cases.filter(status='ongoing').count()

    return render(request, 'dashboard.html', {
        'cases': cases,
        'activities': activities,
        'request': request,
        'total_cases': total_cases,
        'pending_cases': pending_cases,
        'high_priority_cases': high_priority_cases,
        'closed_cases': closed_cases,
        'ongoing_cases': ongoing_cases,
    })



@user_passes_test(is_admin, login_url='login')
def create_case(request):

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

    case = get_object_or_404(Case, id=id, is_deleted=False)

    ActivityLog.objects.create(
        action="Case Soft Deleted",
        case=case
    )

    case.is_deleted = True
    case.save()
    messages.success(request, 'Case soft deleted successfully.')

    return redirect('dashboard')


@login_required
def restore_case(request, id):
    case = get_object_or_404(Case, id=id, is_deleted=True)
    case.is_deleted = False
    case.save()
    ActivityLog.objects.create(
        action="Case Restored",
        case=case
    )
    messages.success(request, 'Case restored successfully.')
    return redirect('dashboard')


@login_required
def deleted_cases(request):
    cases = Case.objects.filter(is_deleted=True).order_by('-created_at')
    return render(request, 'deleted_cases.html', {
        'cases': cases,
        'request': request,
    })


@login_required
def settings(request):
    return render(request, 'settings.html', {
        'request': request,
    })


@login_required
def office_cases(request, office):
    office = office.lower()
    choices = dict(Case.OFFICE_CHOICES)

    if office == 'all':
        cases = Case.objects.filter(office='all', is_deleted=False).order_by('-created_at')
        office_label = 'All Offices'
        office_code = 'all'
    else:
        if office not in choices:
            raise Http404("Office not found")
        cases = Case.objects.filter(Q(office=office) | Q(office='all'), is_deleted=False).order_by('-created_at')
        office_label = choices[office]
        office_code = office

    return render(request, 'office_cases.html', {
        'cases': cases,
        'office_label': office_label,
        'office_code': office_code,
        'request': request,
    })


@login_required
def case_detail(request, id):
    case = get_object_or_404(Case, id=id)
    return render(request, 'case_detail.html', {
        'case': case,
        'request': request,
    })

