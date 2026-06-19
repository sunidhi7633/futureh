from django import forms
from django.forms import inlineformset_factory

from .models import Industry, IndustryBlock, IndustryFAQ, IndustryNewsItem, IndustryProduct

_CTRL = {'class': 'form-control'}
_CTRL_SM = {'class': 'form-control form-control-sm'}
_SEL = {'class': 'form-select'}
_SEL_SM = {'class': 'form-select form-select-sm'}


class IndustryForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            self.fields['is_active'].initial = True

    def clean_group(self):
        group = self.cleaned_data.get('group')
        valid_groups = {choice[0] for choice in Industry.GROUP_CHOICES}
        if group not in valid_groups:
            raise forms.ValidationError('Please select a valid industry group.')
        return group

    class Meta:
        model = Industry
        fields = [
            'name', 'slug', 'group', 'is_active', 'order',
            'hero_image', 'hero_image_alt', 'hero_tag', 'hero_title', 'hero_subtitle',
            'cta_title', 'cta_text', 'cta_button_text', 'cta_button_link',
            'meta_title', 'meta_description',
        ]
        widgets = {
            'name': forms.TextInput(attrs={**_CTRL, 'placeholder': 'e.g., Healthcare'}),
            'slug': forms.TextInput(attrs={**_CTRL, 'placeholder': 'auto-generated if left blank'}),
            'group': forms.Select(attrs=_SEL),
            'order': forms.NumberInput(attrs={**_CTRL, 'min': 0}),
            'hero_image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'hero_image_alt': forms.TextInput(attrs={**_CTRL, 'placeholder': 'e.g., Healthcare professionals reviewing data'}),
            'hero_tag': forms.TextInput(attrs={**_CTRL, 'placeholder': 'e.g., Healthcare Solutions'}),
            'hero_title': forms.TextInput(attrs={**_CTRL, 'placeholder': 'e.g., Healthcare Industry'}),
            'hero_subtitle': forms.Textarea(attrs={**_CTRL, 'rows': 3}),
            'cta_title': forms.TextInput(attrs=_CTRL),
            'cta_text': forms.Textarea(attrs={**_CTRL, 'rows': 2}),
            'cta_button_text': forms.TextInput(attrs=_CTRL),
            'cta_button_link': forms.TextInput(attrs={**_CTRL, 'placeholder': '/contact/'}),
            'meta_title': forms.TextInput(attrs={**_CTRL, 'placeholder': 'e.g., Healthcare Industry (max 70 chars)'}),
            'meta_description': forms.Textarea(attrs={**_CTRL, 'rows': 3, 'placeholder': 'SEO description shown in Google results (max 170 chars)'}),
        }


class IndustryBlockForm(forms.ModelForm):
    class Meta:
        model = IndustryBlock
        fields = ['title', 'description', 'image', 'image_alt', 'order']
        widgets = {
            'title': forms.TextInput(attrs=_CTRL_SM),
            'description': forms.Textarea(attrs={**_CTRL_SM, 'rows': 3}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control form-control-sm'}),
            'image_alt': forms.TextInput(attrs={**_CTRL_SM, 'placeholder': 'Alt text for this image'}),
            'order': forms.NumberInput(attrs={**_CTRL_SM, 'min': 0, 'style': 'width:90px'}),
        }


class IndustryNewsItemForm(forms.ModelForm):
    class Meta:
        model = IndustryNewsItem
        fields = ['image', 'image_alt', 'title', 'size', 'link', 'order']
        widgets = {
            'image': forms.ClearableFileInput(attrs={'class': 'form-control form-control-sm'}),
            'image_alt': forms.TextInput(attrs={**_CTRL_SM, 'placeholder': 'Alt text for this image'}),
            'title': forms.TextInput(attrs=_CTRL_SM),
            'size': forms.Select(attrs=_SEL_SM),
            'link': forms.URLInput(attrs={**_CTRL_SM, 'placeholder': 'https://... (optional)'}),
            'order': forms.NumberInput(attrs={**_CTRL_SM, 'min': 0, 'style': 'width:90px'}),
        }


BlockFormSet = inlineformset_factory(
    Industry,
    IndustryBlock,
    form=IndustryBlockForm,
    extra=2,
    can_delete=True,
)

NewsFormSet = inlineformset_factory(
    Industry,
    IndustryNewsItem,
    form=IndustryNewsItemForm,
    extra=3,
    can_delete=True,
)


class IndustryProductForm(forms.ModelForm):
    class Meta:
        model = IndustryProduct
        fields = ['title', 'media_type', 'image', 'image_alt', 'video_url', 'description', 'button_text', 'button_link', 'order']
        widgets = {
            'title':       forms.TextInput(attrs=_CTRL_SM),
            'media_type':  forms.Select(attrs=_SEL_SM),
            'image':       forms.ClearableFileInput(attrs={'class': 'form-control form-control-sm'}),
            'image_alt':   forms.TextInput(attrs={**_CTRL_SM, 'placeholder': 'Alt text for this product image'}),
            'video_url':   forms.URLInput(attrs={**_CTRL_SM, 'placeholder': 'https://www.youtube.com/embed/…'}),
            'description': forms.Textarea(attrs={**_CTRL_SM, 'rows': 4, 'placeholder': 'Product description (HTML supported)'}),
            'button_text': forms.TextInput(attrs={**_CTRL_SM, 'placeholder': 'Learn More'}),
            'button_link': forms.TextInput(attrs={**_CTRL_SM, 'placeholder': '/contact/'}),
            'order':       forms.NumberInput(attrs={**_CTRL_SM, 'min': 0, 'style': 'width:90px'}),
        }


class IndustryFAQForm(forms.ModelForm):
    class Meta:
        model = IndustryFAQ
        fields = ['question', 'answer', 'order']
        widgets = {
            'question': forms.TextInput(attrs={**_CTRL_SM, 'placeholder': 'Frequently asked question…'}),
            'answer':   forms.Textarea(attrs={**_CTRL_SM, 'rows': 4, 'placeholder': 'Answer (HTML supported)'}),
            'order':    forms.NumberInput(attrs={**_CTRL_SM, 'min': 0, 'style': 'width:90px'}),
        }


ProductFormSet = inlineformset_factory(
    Industry,
    IndustryProduct,
    form=IndustryProductForm,
    extra=2,
    can_delete=True,
)

FAQFormSet = inlineformset_factory(
    Industry,
    IndustryFAQ,
    form=IndustryFAQForm,
    extra=3,
    can_delete=True,
)
