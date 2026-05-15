from django.http import Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required

from .forms import CaseForm
from .models import Case, ActivityLog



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

    cases = Case.objects.all().order_by('-created_at')

    q = request.GET.get('q')
    if q:
        cases = cases.filter(case_no__icontains=q)

    status = request.GET.get('status')
    if status:
        cases = cases.filter(status=status)

    priority = request.GET.get('priority')
    if priority:
        cases = cases.filter(priority=priority)

    date_submission = request.GET.get('date_submission')
    if date_submission:
        cases = cases.filter(date_submission=date_submission)

    activities = ActivityLog.objects.order_by('-created_at')[:5]

    total_cases = Case.objects.count()
    pending_cases = Case.objects.filter(status='pending').count()
    ongoing_cases = Case.objects.filter(status='ongoing').count()
    closed_cases = Case.objects.filter(status='closed').count()
    high_priority_cases = Case.objects.filter(priority='high').count()

    return render(request, 'dashboard.html', {
        'cases': cases,
        'activities': activities,
        'total_cases': total_cases,
        'pending_cases': pending_cases,
        'ongoing_cases': ongoing_cases,
        'closed_cases': closed_cases,
        'high_priority_cases': high_priority_cases,
        'request': request,
    })



@login_required
def create_case(request):

    if request.method == 'POST':
        case_form = CaseForm(request.POST)

        if case_form.is_valid():
            # If the user selects ALL, create copies for each real office.
            selected_office = case_form.cleaned_data.get('office')

            if selected_office == 'all':
                offices_to_create = ['hr', 'planning', 'regional']
                created_cases = []

                for office_code in offices_to_create:

                    # Create a fresh instance per office (so case_no increments correctly).
                    base = case_form.save(commit=False)

                    base.pk = None
                    base.office = office_code
                    # Ensure Case.save() always regenerates a fresh unique case_no.
                    base.case_no = None
                    base.save()

                    created_cases.append(base)

                    ActivityLog.objects.create(
                        action=f"Case Created for {office_code.upper()}",
                        case=base,
                    )


                messages.success(request, 'Case created successfully for HR, Planning, and Regional offices.')
                return redirect('dashboard')

            # Default behavior: create a single case.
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

    case = get_object_or_404(Case, id=id)

    ActivityLog.objects.create(
        action="Case Deleted",
        case=case
    )

    case.delete()
    messages.success(request, 'Case deleted successfully.')

    return redirect('dashboard')


@login_required
def office_cases(request, office):
    office = office.lower()
    choices = dict(Case.OFFICE_CHOICES)
    if office not in choices:
        raise Http404("Office not found")

    cases = Case.objects.filter(office=office).order_by('-created_at')

    return render(request, 'office_cases.html', {
        'cases': cases,
        'office_label': choices[office],
        'office_code': office,
        'request': request,
    })


@login_required
def case_detail(request, id):
    case = get_object_or_404(Case, id=id)
    return render(request, 'case_detail.html', {
        'case': case,
        'request': request,
    })






