from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User

class UserRegistration(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('user', 'User'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    username = models.CharField(max_length=150, unique=True)
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    password = models.CharField(max_length=255)  # Store plain password temporarily
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.name} - {self.status}"
    
    class Meta:
        ordering = ['-created_at']

class Case(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('ongoing', 'Ongoing'),
        ('closed', 'Closed'),
    ]

    PRIORITY_CHOICES = [
        ('high', 'High'),
        ('medium', 'Medium'),
        ('low', 'Low'),
    ]

    OFFICE_CHOICES = [
        ('hr', 'HR'),
        ('regional', 'Regional'),
        ('planning', 'Planning'),
    ]

    Date_SUBMISSION_CHOICES = [
        ('1st Quarter', '1ST QUARTER'),
        ('2nd Quarter', '2ND QUARTER'),
        ('3rd Quarter', '3RD QUARTER'),
        ('4th Quarter', '4TH QUARTER'),
    ]

    case_no = models.CharField(max_length=20)
    office = models.CharField(max_length=20, choices=OFFICE_CHOICES)
    offices = models.TextField(
        default='',
        blank=True,
        help_text='Comma-separated list of offices (hr, regional, planning)'
    )
    deadline = models.DateField()
    status = models.CharField(
    max_length=10,
    choices=STATUS_CHOICES,
    blank=True,
    null=True
    )
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    # Legal case fields
    date_submission = models.CharField(max_length=20, choices=Date_SUBMISSION_CHOICES, blank=True, null=True)
    date_received = models.DateField(null=True, blank=True)
    originating_office = models.CharField(max_length=100, null=True, blank=True)
    complainant = models.CharField(max_length=100, null=True, blank=True)
    respondent_name = models.CharField(max_length=100, null=True, blank=True)
    nature_offense = models.TextField(null=True, blank=True)
    show_cause_order = models.TextField(null=True, blank=True)
    answer = models.DateField(null=True, blank=True)
    pir = models.TextField(null=True, blank=True)
    formal_charge = models.TextField(null=True, blank=True)
    date_received_answer = models.DateField(null=True, blank=True)
    remarks = models.TextField(null=True, blank=True)
    resolution = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.case_no

    @property
    def is_overdue(self):
        if self.deadline:
            return self.deadline < timezone.localdate()
        return False

    @property
    def deadline_is_near(self):
        """Check if deadline is within 2-5 days from today"""
        if self.deadline:
            days_until_deadline = (self.deadline - timezone.localdate()).days
            return 2 <= days_until_deadline <= 5
        return False

    @property
    def is_deleted(self):
        return self.deleted_at is not None
    
    def get_offices_list(self):
        """Get list of offices for this case"""
        if self.offices:
            return [o.strip() for o in self.offices.split(',')]
        return [self.office] if self.office else []
    
    def get_office_labels(self):
        """Get display labels for offices"""
        office_dict = dict(self.OFFICE_CHOICES)
        return [office_dict.get(o, o) for o in self.get_offices_list()]
    
    def get_display_office(self, current_office):
        """
        Get the office to display based on the current viewing office context
        If the case belongs to multiple offices, return the current office being viewed
        Otherwise return the primary office
        """
        offices_list = self.get_offices_list()
        # If case has multiple offices and current_office is one of them, show current_office
        if len(offices_list) > 1 and current_office in offices_list:
            return current_office
        # Otherwise show the primary office
        return self.office
    
    def set_offices(self, offices_list):
        """Set offices from a list"""
        if offices_list:
            self.offices = ','.join(offices_list)
            # Only set primary office if there's exactly one office
            # If multiple offices, don't set a primary (or set to first for compatibility)
            if len(offices_list) == 1:
                self.office = offices_list[0]
            else:
                # For multiple offices, keep the existing office or set to first
                if not self.office or self.office not in offices_list:
                    self.office = offices_list[0]
    
    class Meta:
        unique_together = ('case_no', 'office')


class ActivityLog(models.Model):
    ACTION_CHOICES = [
        ('created', 'Created'),
        ('updated', 'Updated'),
        ('deleted', 'Deleted'),

    ]
    action = models.CharField(max_length=255)
    case = models.ForeignKey(Case, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.action
    
class Meta:
    ordering = ['deadline']