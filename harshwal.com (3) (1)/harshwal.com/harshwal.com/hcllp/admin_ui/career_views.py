from __future__ import annotations

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from careers.models import CareerJob, CareerPageSettings, CareerRichContent, CareerSliderItem, CareerWhyItem


def _is_staff(user) -> bool:
    return bool(user and user.is_authenticated and (user.is_staff or user.is_superuser))


staff_required = user_passes_test(_is_staff, login_url="admin_panel:login")


# ── Forms ─────────────────────────────────────────────────────────────────────

class CareerPageSettingsForm(forms.ModelForm):
    class Meta:
        model = CareerPageSettings
        fields = '__all__'
        widgets = {
            'hero_title':               forms.TextInput(attrs={'class': 'form-control'}),
            'hero_subtitle':            forms.TextInput(attrs={'class': 'form-control'}),
            'hero_description':         forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'hero_media_type':          forms.Select(attrs={'class': 'form-select'}),
            'hero_image':               forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'hero_image_alt':           forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Harshwal office team at work'}),
            'hero_video_url':           forms.URLInput(attrs={'class': 'form-control',
                                                               'placeholder': 'https://www.youtube.com/embed/VIDEO_ID'}),
            'hero_video_file':          forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'hero_video_title':         forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Harshwal careers hero video (for screen readers)'}),
            # Contact section
            'contact_title':            forms.TextInput(attrs={'class': 'form-control'}),
            'contact_subtitle':         forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'contact_bg_media_type':    forms.Select(attrs={'class': 'form-select'}),
            'contact_bg_image':         forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'contact_bg_image_alt':     forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Office reception area'}),
            'contact_bg_video_file':    forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'contact_bg_video_url':     forms.URLInput(attrs={'class': 'form-control',
                                                               'placeholder': 'https://www.youtube.com/embed/VIDEO_ID'}),
            'contact_bg_video_title':   forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Harshwal careers contact section video (for screen readers)'}),
            # SEO
            'meta_title':               forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Careers at Harshwal & Company (max 70 chars)'}),
            'meta_description':         forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'SEO description shown in Google results (max 170 chars)'}),
        }


class CareerRichContentForm(forms.ModelForm):
    class Meta:
        model = CareerRichContent
        fields = ['title', 'subtitle', 'media_type', 'image', 'image_alt', 'video_url', 'video_file', 'video_title', 'media_position', 'content', 'order']
        widgets = {
            'title':          forms.TextInput(attrs={'class': 'form-control'}),
            'subtitle':       forms.TextInput(attrs={'class': 'form-control'}),
            'media_type':     forms.Select(attrs={'class': 'form-select', 'id': 'id_career_media_type'}),
            'image':          forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'image_alt':      forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Team working together in the office'}),
            'video_url':      forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://www.youtube.com/embed/VIDEO_ID'}),
            'video_file':     forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'video_title':    forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Careers at Harshwal team culture video (for screen readers)'}),
            'media_position': forms.Select(attrs={'class': 'form-select'}),
            'order':          forms.NumberInput(attrs={'class': 'form-control'}),
        }


class CareerWhyItemForm(forms.ModelForm):
    class Meta:
        model = CareerWhyItem
        fields = '__all__'
        widgets = {
            'icon':        forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'fas fa-lightbulb'}),
            'title':       forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'order':       forms.NumberInput(attrs={'class': 'form-control'}),
        }


class CareerJobForm(forms.ModelForm):
    class Meta:
        model = CareerJob
        fields = ['title', 'qualifications', 'requirements', 'image', 'image_alt', 'image_on_left', 'is_active', 'order']
        widgets = {
            'title':         forms.TextInput(attrs={'class': 'form-control'}),
            # qualifications and requirements use CKEditor widget automatically (RichTextField)
            'image':         forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'image_alt':     forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Senior Accountant role at Harshwal & Company LLP'}),
            'image_on_left': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_active':     forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'order':         forms.NumberInput(attrs={'class': 'form-control'}),
        }


# ── Hero Settings ─────────────────────────────────────────────────────────────

@staff_required
def career_hero(request):
    settings_obj = CareerPageSettings.objects.first()
    if not settings_obj:
        settings_obj = CareerPageSettings()
    if request.method == 'POST':
        form = CareerPageSettingsForm(request.POST, request.FILES, instance=settings_obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Career hero settings saved.')
            return redirect('admin_panel:career_hero')
    else:
        form = CareerPageSettingsForm(instance=settings_obj)
    return render(request, 'admin_panel/sections/career_hero.html', {
        'form': form,
        'settings': settings_obj,
        'active': 'careers',
    })


# ── Rich Content Sections ─────────────────────────────────────────────────────

@staff_required
def career_rich_list(request):
    items = CareerRichContent.objects.order_by('order')
    return render(request, 'admin_panel/sections/career_rich_list.html', {
        'items': items,
        'active': 'careers',
    })


@staff_required
def career_rich_add(request):
    if request.method == 'POST':
        form = CareerRichContentForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Rich content section added.')
            return redirect('admin_panel:career_rich_list')
    else:
        form = CareerRichContentForm(initial={'order': CareerRichContent.objects.count()})
    return render(request, 'admin_panel/sections/career_rich_form.html', {
        'form': form,
        'page_title': 'Add Rich Content Section',
        'active': 'careers',
    })


@staff_required
def career_rich_edit(request, pk):
    item = get_object_or_404(CareerRichContent, pk=pk)
    if request.method == 'POST':
        form = CareerRichContentForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, 'Rich content section updated.')
            return redirect('admin_panel:career_rich_list')
    else:
        form = CareerRichContentForm(instance=item)
    return render(request, 'admin_panel/sections/career_rich_form.html', {
        'form': form,
        'item': item,
        'page_title': 'Edit Rich Content Section',
        'active': 'careers',
    })


@staff_required
def career_rich_delete(request, pk):
    item = get_object_or_404(CareerRichContent, pk=pk)
    if request.method == 'POST':
        item.delete()
        messages.success(request, 'Rich content section deleted.')
        return redirect('admin_panel:career_rich_list')
    return render(request, 'admin_panel/sections/career_rich_delete.html', {
        'item': item,
        'active': 'careers',
    })


# ── Why Work With Us Items ────────────────────────────────────────────────────

@staff_required
def career_why_list(request):
    items = CareerWhyItem.objects.order_by('order')
    return render(request, 'admin_panel/sections/career_why_list.html', {
        'items': items,
        'active': 'careers',
    })


@staff_required
def career_why_add(request):
    if request.method == 'POST':
        form = CareerWhyItemForm(request.POST)
        if form.is_valid():
            item = form.save()
            messages.success(request, f'Why Work item "{item.title}" added.')
            return redirect('admin_panel:career_why_list')
    else:
        form = CareerWhyItemForm()
    return render(request, 'admin_panel/sections/career_why_form.html', {
        'form': form,
        'page_title': 'Add Why Work Item',
        'active': 'careers',
    })


@staff_required
def career_why_edit(request, pk):
    item = get_object_or_404(CareerWhyItem, pk=pk)
    if request.method == 'POST':
        form = CareerWhyItemForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, f'Why Work item "{item.title}" updated.')
            return redirect('admin_panel:career_why_list')
    else:
        form = CareerWhyItemForm(instance=item)
    return render(request, 'admin_panel/sections/career_why_form.html', {
        'form': form,
        'item': item,
        'page_title': 'Edit Why Work Item',
        'active': 'careers',
    })


@staff_required
def career_why_delete(request, pk):
    item = get_object_or_404(CareerWhyItem, pk=pk)
    if request.method == 'POST':
        title = item.title
        item.delete()
        messages.success(request, f'Why Work item "{title}" deleted.')
        return redirect('admin_panel:career_why_list')
    return render(request, 'admin_panel/sections/career_why_delete.html', {
        'item': item,
        'active': 'careers',
    })


# ── Jobs ──────────────────────────────────────────────────────────────────────

@staff_required
def career_job_list(request):
    qs = CareerJob.objects.order_by('order')
    paginator = Paginator(qs, 20)
    page_obj = paginator.get_page(request.GET.get('page', 1))
    return render(request, 'admin_panel/sections/career_job_list.html', {
        'page_obj': page_obj,
        'active': 'careers',
    })


@staff_required
def career_job_add(request):
    if request.method == 'POST':
        form = CareerJobForm(request.POST, request.FILES)
        if form.is_valid():
            job = form.save()
            messages.success(request, f'Job "{job.title}" created.')
            return redirect('admin_panel:career_job_list')
    else:
        form = CareerJobForm()
    return render(request, 'admin_panel/sections/career_job_form.html', {
        'form': form,
        'page_title': 'Add Job',
        'active': 'careers',
    })


@staff_required
def career_job_edit(request, pk):
    job = get_object_or_404(CareerJob, pk=pk)
    if request.method == 'POST':
        form = CareerJobForm(request.POST, request.FILES, instance=job)
        if form.is_valid():
            form.save()
            messages.success(request, f'Job "{job.title}" updated.')
            return redirect('admin_panel:career_job_list')
    else:
        form = CareerJobForm(instance=job)
    return render(request, 'admin_panel/sections/career_job_form.html', {
        'form': form,
        'job': job,
        'page_title': 'Edit Job',
        'active': 'careers',
    })


@staff_required
def career_job_delete(request, pk):
    job = get_object_or_404(CareerJob, pk=pk)
    if request.method == 'POST':
        title = job.title
        job.delete()
        messages.success(request, f'Job "{title}" deleted.')
        return redirect('admin_panel:career_job_list')
    return render(request, 'admin_panel/sections/career_job_delete.html', {
        'job': job,
        'active': 'careers',
    })


# ── Slider Items ──────────────────────────────────────────────────────────────

class CareerSliderItemForm(forms.ModelForm):
    class Meta:
        model = CareerSliderItem
        fields = ['image', 'image_alt', 'title', 'description', 'order']
        widgets = {
            'image':       forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'image_alt':   forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Harshwal team at the office'}),
            'title':       forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'order':       forms.NumberInput(attrs={'class': 'form-control'}),
        }


@staff_required
def career_slider_list(request):
    items = CareerSliderItem.objects.order_by('order')
    return render(request, 'admin_panel/sections/career_slider_list.html', {
        'items': items,
        'active': 'careers',
    })


@staff_required
def career_slider_add(request):
    if request.method == 'POST':
        form = CareerSliderItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save()
            messages.success(request, f'Slide "{item.title}" added.')
            return redirect('admin_panel:career_slider_list')
    else:
        form = CareerSliderItemForm(initial={'order': CareerSliderItem.objects.count()})
    return render(request, 'admin_panel/sections/career_slider_form.html', {
        'form': form,
        'page_title': 'Add Slider Item',
        'active': 'careers',
    })


@staff_required
def career_slider_edit(request, pk):
    item = get_object_or_404(CareerSliderItem, pk=pk)
    if request.method == 'POST':
        form = CareerSliderItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, f'Slide "{item.title}" updated.')
            return redirect('admin_panel:career_slider_list')
    else:
        form = CareerSliderItemForm(instance=item)
    return render(request, 'admin_panel/sections/career_slider_form.html', {
        'form': form,
        'item': item,
        'page_title': f'Edit — {item.title}',
        'active': 'careers',
    })


@staff_required
def career_slider_delete(request, pk):
    item = get_object_or_404(CareerSliderItem, pk=pk)
    if request.method == 'POST':
        title = item.title
        item.delete()
        messages.success(request, f'Slide "{title}" deleted.')
        return redirect('admin_panel:career_slider_list')
    return render(request, 'admin_panel/sections/career_slider_delete.html', {
        'item': item,
        'active': 'careers',
    })
