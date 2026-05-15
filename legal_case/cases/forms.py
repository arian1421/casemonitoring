from django import forms
from django.contrib.auth.models import User
from .models import Case


class UserProfileForm(forms.ModelForm):
    """Form for editing user profile information including username and password"""
    current_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Current Password'
        }),
        required=False,
        help_text='Required only if changing password or username'
    )
    new_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'New Password'
        }),
        required=False,
        help_text='Leave blank to keep current password'
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm New Password'
        }),
        required=False,
        help_text='Must match the new password'
    )
    
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Username'
            }),
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'First Name'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Last Name'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Email Address'
            }),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        current_password = cleaned_data.get('current_password')
        new_password = cleaned_data.get('new_password')
        confirm_password = cleaned_data.get('confirm_password')
        username = cleaned_data.get('username')
        
        # Check if username is being changed and current password is provided
        if username and username != self.instance.username:
            if not current_password:
                raise forms.ValidationError('Current password is required to change username')
        
        # Check if password is being changed
        if new_password or confirm_password:
            if not current_password:
                raise forms.ValidationError('Current password is required to change password')
            if new_password != confirm_password:
                raise forms.ValidationError('New passwords do not match')
            if len(new_password) < 8:
                raise forms.ValidationError('New password must be at least 8 characters long')
        
        return cleaned_data


class CaseForm(forms.ModelForm):
    # Multi-select field for offices
    offices = forms.MultipleChoiceField(
        choices=[
            ('hr', 'HR'),
            ('regional', 'Regional'),
            ('planning', 'Planning'),
            ('all', 'All Offices'),
        ],
        widget=forms.CheckboxSelectMultiple,
        required=True,
        help_text='Select all offices this case should be assigned to'
    )
    
    class Meta:
        model = Case
        fields = [
            'case_no',
            'offices',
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
            'date-submission': forms.DateInput(attrs={'type': 'date'}),
            'date_received': forms.DateInput(attrs={'type': 'date'}),
            'date_received_answer': forms.DateInput(attrs={'type': 'date'}),
            'nature_offense': forms.Textarea(attrs={'rows': 3}),
            'show_cause_order': forms.Textarea(attrs={'rows': 3}),
            'answer': forms.DateInput(attrs={'type': 'date'}),
            'pir': forms.Textarea(attrs={'rows': 3}),
            'formal_charge': forms.Textarea(attrs={'rows': 3}),
            'remarks': forms.Textarea(attrs={'rows': 3}),
            'resolution': forms.Textarea(attrs={'rows':3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Pre-populate offices field if editing existing case
        if self.instance.pk:
            offices_list = self.instance.get_offices_list()
            self.fields['offices'].initial = offices_list
    
    def clean(self):
        cleaned_data = super().clean()
        offices_list = cleaned_data.get('offices', [])
        
        # If "all" is selected, expand it to all offices
        if 'all' in offices_list:
            offices_list = ['hr', 'regional', 'planning']
            cleaned_data['offices'] = offices_list
        
        if not offices_list:
            raise forms.ValidationError('Please select at least one office.')
        
        return cleaned_data
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        # Save the selected offices
        offices_list = self.cleaned_data.get('offices', [])
        instance.set_offices(offices_list)
        if commit:
            instance.save()
        return instance