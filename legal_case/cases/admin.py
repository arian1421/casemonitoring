from django.contrib import admin
from .models import Case, ActivityLog, UserRegistration

class CaseAdmin(admin.ModelAdmin):
    list_display = ('case_no', 'office', 'status', 'priority', 'deleted_at')
    list_filter = ('status', 'priority', 'office', 'deleted_at')
    search_fields = ('case_no', 'case_no')
    readonly_fields = ('created_at', 'deleted_at', 'case_no')
    
    fieldsets = (
        ('Case Information', {
            'fields': ('case_no', 'office', 'status', 'priority', 'deadline', 'date_submission')
        }),
        ('Legal Case Details', {
            'fields': ('date_received', 'originating_office', 'complainant', 'respondent_name', 
                      'nature_offense', 'show_cause_order', 'answer', 'pir', 'formal_charge',
                      'date_received_answer', 'remarks', 'resolution')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'deleted_at'),
            'classes': ('collapse',)
        }),
    )

class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ('action', 'case', 'created_at')
    list_filter = ('action', 'created_at')
    search_fields = ('case__case_no', 'action')
    readonly_fields = ('created_at',)

class UserRegistrationAdmin(admin.ModelAdmin):
    list_display = ('username', 'name', 'email', 'role', 'status', 'created_at', 'approved_by')
    list_filter = ('status', 'role', 'created_at')
    search_fields = ('username', 'name', 'email')
    readonly_fields = ('created_at', 'approved_at')
    
    fieldsets = (
        ('Registration Information', {
            'fields': ('username', 'name', 'email', 'role', 'status')
        }),
        ('Approval Details', {
            'fields': ('approved_by', 'approved_at', 'rejection_reason'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['approve_registrations', 'reject_registrations']
    
    def approve_registrations(self, request, queryset):
        """Action to approve multiple registrations at once"""
        from django.contrib.auth.models import User
        from django.utils import timezone
        
        count = 0
        for registration in queryset.filter(status='pending'):
            try:
                # Check if username is already taken
                if User.objects.filter(username=registration.username).exists():
                    self.message_user(request, f'Username {registration.username} is already taken. Cannot approve {registration.name}.', level='ERROR')
                    continue
                
                # Create user with the username from registration
                User.objects.create_user(
                    username=registration.username,
                    email=registration.email,
                    password=registration.password,
                    first_name=registration.name.split()[0] if registration.name else '',
                    last_name=' '.join(registration.name.split()[1:]) if len(registration.name.split()) > 1 else ''
                )
                
                # Update registration
                registration.status = 'approved'
                registration.approved_by = request.user
                registration.approved_at = timezone.now()
                registration.save()
                count += 1
            except Exception as e:
                self.message_user(request, f'Error approving {registration.name}: {str(e)}', level='ERROR')
        
        self.message_user(request, f'{count} registration(s) approved successfully.')
    
    approve_registrations.short_description = 'Approve selected registrations'
    
    def reject_registrations(self, request, queryset):
        """Action to reject multiple registrations at once"""
        updated = queryset.filter(status='pending').update(
            status='rejected',
            approved_by=request.user,
            rejection_reason='Rejected by admin'
        )
        self.message_user(request, f'{updated} registration(s) rejected.')
    
    reject_registrations.short_description = 'Reject selected registrations'

admin.site.register(Case, CaseAdmin)
admin.site.register(ActivityLog, ActivityLogAdmin)
admin.site.register(UserRegistration, UserRegistrationAdmin)