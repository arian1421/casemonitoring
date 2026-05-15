from django import forms
from .models import Case


class CaseForm(forms.ModelForm):
    class Meta:
        model = Case
        fields = [
            'case_no',
            'office',
            'deadline',
            'status',
            'priority',
            'date_submission',
            'date_received',
            'originating_office',
            'complainant',
            'respondent_name',
            'nature_offense',
            'show_cause_order',
            'answer',
            'pir',
            'formal_charge',
            'date_received_answer',
            'remarks',
            'resolution'
        ]

        widgets = {
            'deadline': forms.DateInput(attrs={'type': 'date'}),
            'date_received': forms.DateInput(attrs={'type': 'date'}),
            'date_received_answer': forms.DateInput(attrs={'type': 'date'}),
            'nature_offense': forms.Textarea(attrs={'rows': 3}),
            'show_cause_order': forms.Textarea(attrs={'rows': 3}),
            'answer': forms.DateInput(attrs={'type': 'date'}),
            'pir': forms.DateInput(attrs={'type': 'date'}),
            'formal_charge': forms.Textarea(attrs={'rows': 3}),
            'remarks': forms.Textarea(attrs={'rows': 3}),
            'resolution': forms.Textarea(attrs={'rows':3}),
        }