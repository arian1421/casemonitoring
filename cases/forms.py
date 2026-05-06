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
            'first_quarter',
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
            'remarks'
        ]

        widgets = {
            'deadline': forms.DateInput(attrs={'type': 'date'}),
            'first_quarter': forms.DateInput(attrs={'type': 'date'}),
            'date_received': forms.DateInput(attrs={'type': 'date'}),
            'date_received_answer': forms.DateInput(attrs={'type': 'date'}),
            'nature_offense': forms.Textarea(attrs={'rows': 3}),
            'show_cause_order': forms.Textarea(attrs={'rows': 3}),
            'answer': forms.Textarea(attrs={'rows': 3}),
            'pir': forms.Textarea(attrs={'rows': 3}),
            'formal_charge': forms.Textarea(attrs={'rows': 3}),
            'remarks': forms.Textarea(attrs={'rows': 3}),
        }