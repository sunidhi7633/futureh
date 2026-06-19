from __future__ import annotations

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import get_object_or_404, redirect, render

from dynamic_services.models import (
    DynamicService, ServiceHero, ServiceContentSection,
    ServiceRichContent, ServiceSliderItem, ServiceFAQ,
)


def _is_staff(user) -> bool:
    return bool(user and user.is_authenticated and (user.is_staff or user.is_superuser))

staff_required = user_passes_test(_is_staff, login_url='admin_panel:login')


# ── Forms ─────────────────────────────────────────────────────────────────────

class DynamicServiceForm(forms.ModelForm):
    class Meta:
        model = DynamicService
        fields = ['name', 'slug', 'category', 'is_active', 'order', 'meta_title', 'meta_description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'slug': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
            'meta_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Service Name (max 70 chars)'}),
            'meta_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'SEO description shown in Google results (max 170 chars)'}),
        }


class ServiceHeroForm(forms.ModelForm):
    class Meta:
        model = ServiceHero
        exclude = ['service']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'subtitle': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'media_type': forms.Select(attrs={'class': 'form-select'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'image_alt':   forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Financial advisors reviewing reports (for SEO & accessibility)'}),
            'video_url':   forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://www.youtube.com/embed/VIDEO_ID'}),
            'video_file':  forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'video_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Service hero background video (for screen readers)'}),
            'button_text': forms.TextInput(attrs={'class': 'form-control'}),
            'button_link': forms.TextInput(attrs={'class': 'form-control'}),
        }


class ServiceContentSectionForm(forms.ModelForm):
    class Meta:
        model = ServiceContentSection
        exclude = ['service']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'subtitle': forms.TextInput(attrs={'class': 'form-control'}),
            'media_type': forms.Select(attrs={'class': 'form-select'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'image_alt':   forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Alt text for this section image (for SEO & accessibility)'}),
            'video_url':   forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://www.youtube.com/embed/VIDEO_ID'}),
            'video_file':  forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'video_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Service section video overview (for screen readers)'}),
            'media_position': forms.Select(attrs={'class': 'form-select'}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class ServiceRichContentForm(forms.ModelForm):
    class Meta:
        model = ServiceRichContent
        exclude = ['service']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'subtitle': forms.TextInput(attrs={'class': 'form-control'}),
            'media_type': forms.Select(attrs={'class': 'form-select', 'id': 'id_rich_media_type'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'image_alt':   forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Alt text for this content image (for SEO & accessibility)'}),
            'video_url':   forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://www.youtube.com/embed/VIDEO_ID'}),
            'video_file':  forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'video_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Rich content section video (for screen readers)'}),
            'media_position': forms.Select(attrs={'class': 'form-select'}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class ServiceSliderItemForm(forms.ModelForm):
    class Meta:
        model = ServiceSliderItem
        exclude = ['service']
        widgets = {
            'icon': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'fas fa-star'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'subtitle': forms.TextInput(attrs={'class': 'form-control'}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class ServiceFAQForm(forms.ModelForm):
    class Meta:
        model = ServiceFAQ
        exclude = ['service']
        widgets = {
            'question': forms.TextInput(attrs={'class': 'form-control'}),
            'answer': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
        }


# ── Service CRUD ──────────────────────────────────────────────────────────────

@staff_required
def service_list(request):
    services = DynamicService.objects.all()
    return render(request, 'admin_panel/sections/service_list.html', {
        'services': services, 'active': 'services',
    })


@staff_required
def service_add(request):
    if request.method == 'POST':
        form = DynamicServiceForm(request.POST)
        if form.is_valid():
            svc = form.save()
            messages.success(request, f'Service "{svc.name}" created.')
            return redirect('admin_panel:service_edit', pk=svc.pk)
    else:
        form = DynamicServiceForm()
    return render(request, 'admin_panel/sections/service_form.html', {
        'form': form, 'page_title': 'Add Service', 'active': 'services',
    })


@staff_required
def service_edit(request, pk):
    service = get_object_or_404(DynamicService, pk=pk)
    if request.method == 'POST':
        form = DynamicServiceForm(request.POST, instance=service)
        if form.is_valid():
            form.save()
            messages.success(request, 'Service info updated.')
            return redirect('admin_panel:service_edit', pk=pk)
    else:
        form = DynamicServiceForm(instance=service)
    hero = getattr(service, 'hero', None)
    sections = service.content_sections.order_by('order')
    rich_sections = service.rich_sections.order_by('order')
    slider_items = service.slider_items.order_by('order')
    faqs = service.faqs.order_by('order')
    return render(request, 'admin_panel/sections/service_edit.html', {
        'service': service, 'form': form, 'hero': hero,
        'sections': sections, 'rich_sections': rich_sections,
        'slider_items': slider_items, 'faqs': faqs,
        'active': 'services',
    })


@staff_required
def service_delete(request, pk):
    service = get_object_or_404(DynamicService, pk=pk)
    if request.method == 'POST':
        name = service.name
        service.delete()
        messages.success(request, f'Service "{name}" deleted.')
        return redirect('admin_panel:service_list')
    return render(request, 'admin_panel/sections/service_delete.html', {
        'service': service, 'active': 'services',
    })


# ── Hero ──────────────────────────────────────────────────────────────────────

@staff_required
def service_hero_edit(request, pk):
    service = get_object_or_404(DynamicService, pk=pk)
    hero, _ = ServiceHero.objects.get_or_create(service=service)
    if request.method == 'POST':
        form = ServiceHeroForm(request.POST, request.FILES, instance=hero)
        if form.is_valid():
            form.save()
            messages.success(request, 'Hero settings saved.')
            return redirect('admin_panel:service_hero_edit', pk=pk)
    else:
        form = ServiceHeroForm(instance=hero)
    return render(request, 'admin_panel/sections/service_hero_form.html', {
        'form': form, 'service': service, 'hero': hero,
        'page_title': f'Hero — {service.name}', 'active': 'services',
    })


# ── Content Sections ──────────────────────────────────────────────────────────

@staff_required
def service_section_add(request, pk):
    service = get_object_or_404(DynamicService, pk=pk)
    if request.method == 'POST':
        form = ServiceContentSectionForm(request.POST, request.FILES)
        if form.is_valid():
            section = form.save(commit=False)
            section.service = service
            section.save()
            messages.success(request, f'Section "{section.title}" added.')
            return redirect('admin_panel:service_edit', pk=pk)
    else:
        form = ServiceContentSectionForm(initial={'order': service.content_sections.count()})
    return render(request, 'admin_panel/sections/service_section_form.html', {
        'form': form, 'service': service,
        'page_title': f'Add Content Section — {service.name}', 'active': 'services',
    })


@staff_required
def service_section_edit(request, pk, section_pk):
    service = get_object_or_404(DynamicService, pk=pk)
    section = get_object_or_404(ServiceContentSection, pk=section_pk, service=service)
    if request.method == 'POST':
        form = ServiceContentSectionForm(request.POST, request.FILES, instance=section)
        if form.is_valid():
            form.save()
            messages.success(request, 'Section updated.')
            return redirect('admin_panel:service_edit', pk=pk)
    else:
        form = ServiceContentSectionForm(instance=section)
    return render(request, 'admin_panel/sections/service_section_form.html', {
        'form': form, 'service': service, 'section': section,
        'page_title': f'Edit Section — {service.name}', 'active': 'services',
    })


@staff_required
def service_section_delete(request, pk, section_pk):
    service = get_object_or_404(DynamicService, pk=pk)
    section = get_object_or_404(ServiceContentSection, pk=section_pk, service=service)
    if request.method == 'POST':
        title = section.title
        section.delete()
        messages.success(request, f'Section "{title}" deleted.')
        return redirect('admin_panel:service_edit', pk=pk)
    return render(request, 'admin_panel/sections/service_section_delete.html', {
        'service': service, 'section': section, 'active': 'services',
    })


# ── Rich Content Sections ─────────────────────────────────────────────────────

@staff_required
def service_rich_add(request, pk):
    service = get_object_or_404(DynamicService, pk=pk)
    if request.method == 'POST':
        form = ServiceRichContentForm(request.POST, request.FILES)
        if form.is_valid():
            section = form.save(commit=False)
            section.service = service
            section.save()
            messages.success(request, 'Rich section added.')
            return redirect('admin_panel:service_edit', pk=pk)
    else:
        form = ServiceRichContentForm(initial={'order': service.rich_sections.count()})
    return render(request, 'admin_panel/sections/service_rich_form.html', {
        'form': form, 'service': service,
        'page_title': f'Add Rich Section — {service.name}', 'active': 'services',
    })


@staff_required
def service_rich_edit(request, pk, rich_pk):
    service = get_object_or_404(DynamicService, pk=pk)
    rich = get_object_or_404(ServiceRichContent, pk=rich_pk, service=service)
    if request.method == 'POST':
        form = ServiceRichContentForm(request.POST, request.FILES, instance=rich)
        if form.is_valid():
            form.save()
            messages.success(request, 'Rich section saved.')
            return redirect('admin_panel:service_edit', pk=pk)
    else:
        form = ServiceRichContentForm(instance=rich)
    return render(request, 'admin_panel/sections/service_rich_form.html', {
        'form': form, 'service': service, 'rich': rich,
        'page_title': f'Edit Rich Section — {service.name}', 'active': 'services',
    })


@staff_required
def service_rich_delete(request, pk, rich_pk):
    service = get_object_or_404(DynamicService, pk=pk)
    rich = get_object_or_404(ServiceRichContent, pk=rich_pk, service=service)
    if request.method == 'POST':
        rich.delete()
        messages.success(request, 'Rich section deleted.')
        return redirect('admin_panel:service_edit', pk=pk)
    return render(request, 'admin_panel/sections/service_rich_delete.html', {
        'service': service, 'rich': rich, 'active': 'services',
    })


# ── Slider Items ──────────────────────────────────────────────────────────────

@staff_required
def service_slider_add(request, pk):
    service = get_object_or_404(DynamicService, pk=pk)
    if request.method == 'POST':
        form = ServiceSliderItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.service = service
            item.save()
            messages.success(request, f'Slider item "{item.title}" added.')
            return redirect('admin_panel:service_edit', pk=pk)
    else:
        form = ServiceSliderItemForm(initial={'order': service.slider_items.count()})
    return render(request, 'admin_panel/sections/service_slider_form.html', {
        'form': form, 'service': service,
        'page_title': f'Add Slider Item — {service.name}', 'active': 'services',
    })


@staff_required
def service_slider_edit(request, pk, item_pk):
    service = get_object_or_404(DynamicService, pk=pk)
    item = get_object_or_404(ServiceSliderItem, pk=item_pk, service=service)
    if request.method == 'POST':
        form = ServiceSliderItemForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, 'Slider item updated.')
            return redirect('admin_panel:service_edit', pk=pk)
    else:
        form = ServiceSliderItemForm(instance=item)
    return render(request, 'admin_panel/sections/service_slider_form.html', {
        'form': form, 'service': service, 'item': item,
        'page_title': f'Edit Slider Item — {service.name}', 'active': 'services',
    })


@staff_required
def service_slider_delete(request, pk, item_pk):
    service = get_object_or_404(DynamicService, pk=pk)
    item = get_object_or_404(ServiceSliderItem, pk=item_pk, service=service)
    if request.method == 'POST':
        title = item.title
        item.delete()
        messages.success(request, f'Slider item "{title}" deleted.')
        return redirect('admin_panel:service_edit', pk=pk)
    return render(request, 'admin_panel/sections/service_slider_delete.html', {
        'service': service, 'item': item, 'active': 'services',
    })


# ── FAQs ──────────────────────────────────────────────────────────────────────

@staff_required
def service_faq_add(request, pk):
    service = get_object_or_404(DynamicService, pk=pk)
    if request.method == 'POST':
        form = ServiceFAQForm(request.POST)
        if form.is_valid():
            faq = form.save(commit=False)
            faq.service = service
            faq.save()
            messages.success(request, 'FAQ added.')
            return redirect('admin_panel:service_edit', pk=pk)
    else:
        form = ServiceFAQForm(initial={'order': service.faqs.count()})
    return render(request, 'admin_panel/sections/service_faq_form.html', {
        'form': form, 'service': service,
        'page_title': f'Add FAQ — {service.name}', 'active': 'services',
    })


@staff_required
def service_faq_edit(request, pk, faq_pk):
    service = get_object_or_404(DynamicService, pk=pk)
    faq = get_object_or_404(ServiceFAQ, pk=faq_pk, service=service)
    if request.method == 'POST':
        form = ServiceFAQForm(request.POST, instance=faq)
        if form.is_valid():
            form.save()
            messages.success(request, 'FAQ updated.')
            return redirect('admin_panel:service_edit', pk=pk)
    else:
        form = ServiceFAQForm(instance=faq)
    return render(request, 'admin_panel/sections/service_faq_form.html', {
        'form': form, 'service': service, 'faq': faq,
        'page_title': f'Edit FAQ — {service.name}', 'active': 'services',
    })


@staff_required
def service_faq_delete(request, pk, faq_pk):
    service = get_object_or_404(DynamicService, pk=pk)
    faq = get_object_or_404(ServiceFAQ, pk=faq_pk, service=service)
    if request.method == 'POST':
        q = faq.question
        faq.delete()
        messages.success(request, f'FAQ deleted.')
        return redirect('admin_panel:service_edit', pk=pk)
    return render(request, 'admin_panel/sections/service_faq_delete.html', {
        'service': service, 'faq': faq, 'active': 'services',
    })
