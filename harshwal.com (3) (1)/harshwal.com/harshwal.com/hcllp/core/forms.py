from django import forms
from .models import RFPSubmission


class RFPSubmissionForm(forms.ModelForm):
    
    agreed_to_terms = forms.BooleanField(
        required=True,
        error_messages={'required': 'You must agree to the terms and conditions.'}
    )
    
    class Meta:
        model = RFPSubmission
        fields = [
            'first_name',
            'last_name',
            'job_title',
            'company',
            'email',
            'phone',
            'address',
            'attachment',
            'comments',
            'agreed_to_terms',
        ]
        
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your first name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your last name'}),
            'job_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your job title'}),
            'company': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your company name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter your email address'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your phone number'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter your address', 'rows': 3}),
            'attachment': forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': '.doc,.docx,.pdf,.ppt,.pptx,.txt,.xls,.xlsx,.zip'}),
            'comments': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Any additional comments...', 'rows': 4}),
        }
    
    def clean_attachment(self):
        attachment = self.cleaned_data.get('attachment')
        if attachment:
            if attachment.size > 10 * 1024 * 1024:
                raise forms.ValidationError("File size must be less than 10MB.")
            allowed = ['doc', 'docx', 'pdf', 'ppt', 'pptx', 'txt', 'xls', 'xlsx', 'zip']
            ext = attachment.name.split('.')[-1].lower()
            if ext not in allowed:
                raise forms.ValidationError("Invalid file type.")
        return attachment