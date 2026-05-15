from .models import UserRegistration


def pending_approvals(request):
    """
    Add pending user registrations count to context for all templates
    """
    pending_count = 0
    
    # Only count pending registrations if user is superuser
    if request.user.is_authenticated and request.user.is_superuser:
        pending_count = UserRegistration.objects.filter(status='pending').count()
    
    return {
        'pending_registrations_count': pending_count,
    }
