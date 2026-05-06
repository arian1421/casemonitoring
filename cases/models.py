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
    ]

    case_no = models.CharField(max_length=20, unique=True)
    office = models.CharField(max_length=20, choices=OFFICE_CHOICES)
    deadline = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    created_at = models.DateTimeField(auto_now_add=True)

    # Legal case fields
    first_quarter = models.DateField(null=True, blank=True)
    date_received = models.DateField(null=True, blank=True)
    originating_office = models.CharField(max_length=100, null=True, blank=True)
    complainant = models.CharField(max_length=100, null=True, blank=True)
    respondent_name = models.CharField(max_length=100, null=True, blank=True)
    nature_offense = models.TextField(null=True, blank=True)
    show_cause_order = models.TextField(null=True, blank=True)
    answer = models.TextField(null=True, blank=True)
    pir = models.TextField(null=True, blank=True)
    formal_charge = models.TextField(null=True, blank=True)
    date_received_answer = models.DateField(null=True, blank=True)
    remarks = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.case_no

    @property
    def is_overdue(self):
        return self.deadline < timezone.localdate()


class ActivityLog(models.Model):
    action = models.CharField(max_length=255)
    case = models.ForeignKey(Case, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.action