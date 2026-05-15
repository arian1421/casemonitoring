from django.db import models
from django.utils import timezone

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
        ('all', 'All'),
    ]

    Date_SUBMISSION_CHOICES = [
        ('1st Quarter', '1ST QUARTER'),
        ('2nd Quarter', '2ND QUARTER'),
        ('3rd Quarter', '3RD QUARTER'),
        ('4th Quarter', '4TH QUARTER'),
    ]

    case_no = models.CharField(max_length=20, unique=True)
    office = models.CharField(max_length=20, choices=OFFICE_CHOICES)
    deadline = models.DateField()
    status = models.CharField(
    max_length=10,
    choices=STATUS_CHOICES,
    blank=True,
    null=True
    )
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # Legal case fields
    date_submission = models.CharField(max_length=20, choices=Date_SUBMISSION_CHOICES, blank=True, null=True)
    date_received = models.DateField(null=True, blank=True)
    originating_office = models.CharField(max_length=100, null=True, blank=True)
    complainant = models.CharField(max_length=100, null=True, blank=True)
    respondent_name = models.CharField(max_length=100, null=True, blank=True)
    nature_offense = models.TextField(null=True, blank=True)
    show_cause_order = models.TextField(null=True, blank=True)
    answer = models.DateField(null=True, blank=True)
    pir = models.DateField(null=True, blank=True)
    formal_charge = models.TextField(null=True, blank=True)
    date_received_answer = models.DateField(null=True, blank=True)
    remarks = models.TextField(null=True, blank=True)
    resolution = models.TextField(null=True, blank=True)
    is_deleted = models.BooleanField(default=False)

    def __str__(self):
        return self.case_no

    @property
    def is_overdue(self):
        if self.deadline:
            return self.deadline < timezone.localdate()
        return False

    class Meta:
        ordering = ['deadline']


class ActivityLog(models.Model):
    ACTION_CHOICES = [
        ('created', 'Created'),
        ('updated', 'Updated'),
        ('soft_deleted', 'Soft Deleted'),
        ('restored', 'Restored'),

    ]
    action = models.CharField(max_length=255)
    case = models.ForeignKey(Case, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.action