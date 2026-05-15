from django.db import models, transaction, IntegrityError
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
        ('all', 'ALL'),
        ('hr', 'HR'),
        ('regional', 'Regional'),
        ('planning', 'Planning'),
    ]

    DATE_SUBMISSION_CHOICES = [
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
    date_submission = models.CharField(max_length=20, choices=DATE_SUBMISSION_CHOICES, blank=True, null=True)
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

    @classmethod
    def _generate_case_no(self):
        year = timezone.localdate().year

        existing_count = Case.objects.filter(
            created_at__year=year,
            office=self.office,
            date_submission=self.date_submission
        ).count()

        next_seq = existing_count + 1

        office_map = {
            'hr': 'HR',
            'planning': 'PL',
            'regional': 'RG',
        }

        office_code = office_map.get(self.office, 'GEN')

        return f"{office_code}-{year}-{next_seq:03d}"

    @classmethod
    def _next_seq_for(cls, *, date_submission):
        year = timezone.localdate().year
        prefix = f"{year}-"

        # Lock rows for this year+quarter so parallel creates don't reuse the same seq.
        # SQLite locking is coarse, but transaction still helps in single-process.
        qs = cls.objects.select_for_update().filter(
            case_no__startswith=prefix,
            date_submission=date_submission,
        )

        # Extract the numeric suffix and compute next.
        max_seq = 0
        for cn in qs.values_list('case_no', flat=True):
            try:
                seq = int(cn.split('-')[1])
                max_seq = max(max_seq, seq)
            except (IndexError, ValueError):
                continue

        return max_seq + 1

    def save(self, *args, **kwargs):
        if not self.case_no:
            self.case_no = self._generate_case_no()
        return super().save(*args, **kwargs)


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
        ('deleted', 'Deleted'),

    ]
    action = models.CharField(max_length=255, choices=ACTION_CHOICES)
    case = models.ForeignKey(Case, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.action



