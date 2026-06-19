from django import forms
from .models import ContactSubmission, ContactPageSettings

_ctrl = 'form-control'
_sel  = 'form-select'


class ContactForm(forms.ModelForm):
    class Meta:
        model  = ContactSubmission
        fields = [
            'first_name', 'last_name', 'job_title', 'entity_name',
            'state', 'postal_code', 'email', 'phone', 'message',
        ]
        widgets = {
            'first_name':  forms.TextInput(attrs={'class': _ctrl, 'placeholder': 'First Name'}),
            'last_name':   forms.TextInput(attrs={'class': _ctrl, 'placeholder': 'Last Name'}),
            'job_title':   forms.TextInput(attrs={'class': _ctrl, 'placeholder': 'Job Title'}),
            'entity_name': forms.TextInput(attrs={'class': _ctrl, 'placeholder': 'Entity / Organization Name'}),
            'state':       forms.Select(attrs={'class': _sel}),
            'postal_code': forms.TextInput(attrs={'class': _ctrl, 'placeholder': 'Postal Code'}),
            'email':       forms.EmailInput(attrs={'class': _ctrl, 'placeholder': 'Email Address'}),
            'phone':       forms.TextInput(attrs={'class': _ctrl, 'placeholder': 'Phone Number'}),
            'message':     forms.Textarea(attrs={'class': _ctrl, 'rows': 5, 'placeholder': 'Your message (max 40 words)…'}),
        }

    def clean_message(self):
        message = self.cleaned_data.get('message', '')
        word_count = len(message.split())
        if word_count > 40:
            raise forms.ValidationError(
                f'Please keep your message to 40 words or fewer (you have {word_count}).'
            )
        return message


class ContactPageSettingsForm(forms.ModelForm):
    class Meta:
        model  = ContactPageSettings
        fields = ['hero_title', 'hero_subtitle', 'hero_height',
                  'hero_media_type', 'hero_background', 'hero_background_alt', 'hero_video_file', 'hero_video_url', 'hero_video_title',
                  'notification_email', 'meta_title', 'meta_description']
        widgets = {
            'hero_title':            forms.TextInput(attrs={'class': _ctrl}),
            'hero_subtitle':         forms.Textarea(attrs={'class': _ctrl, 'rows': 2}),
            'hero_background':       forms.ClearableFileInput(attrs={'class': _ctrl}),
            'hero_background_alt':   forms.TextInput(attrs={'class': _ctrl, 'placeholder': 'e.g. Contact us hero background (for screen readers & SEO)'}),
            'hero_height':           forms.Select(attrs={'class': _sel}),
            'hero_media_type':       forms.Select(attrs={'class': _sel}),
            'hero_video_file':       forms.ClearableFileInput(attrs={'class': _ctrl}),
            'hero_video_url':        forms.URLInput(attrs={'class': _ctrl,
                                                           'placeholder': 'https://www.youtube.com/embed/VIDEO_ID'}),
            'hero_video_title':      forms.TextInput(attrs={'class': _ctrl, 'placeholder': 'e.g. Contact page hero background video (for screen readers)'}),
            'notification_email':    forms.EmailInput(attrs={'class': _ctrl}),
            'meta_title':            forms.TextInput(attrs={'class': _ctrl, 'placeholder': 'e.g. Contact Us (max 70 chars)'}),
            'meta_description':      forms.Textarea(attrs={'class': _ctrl, 'rows': 3,
                                                           'placeholder': 'SEO description shown in Google results (max 170 chars)'}),
        }
