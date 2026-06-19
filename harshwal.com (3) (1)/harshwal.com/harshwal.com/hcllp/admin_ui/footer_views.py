from __future__ import annotations

from django import forms as django_forms
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import get_object_or_404, redirect, render
from ckeditor_uploader.widgets import CKEditorUploadingWidget

from footer.models import FooterPage, FooterSection


def _is_staff(user) -> bool:
    return bool(user and user.is_authenticated and (user.is_staff or user.is_superuser))


staff_required = user_passes_test(_is_staff, login_url='admin_panel:login')


class FooterHeroForm(django_forms.ModelForm):
    class Meta:
        model  = FooterPage
        fields = [
            'hero_title', 'hero_subtitle',
            'hero_media_type', 'hero_image', 'hero_image_alt', 'hero_video_url', 'hero_video_file', 'hero_video_title',
            'hero_height', 'meta_title', 'meta_description',
        ]
        widgets = {
            'hero_title':       django_forms.TextInput(attrs={'class': 'form-control'}),
            'hero_subtitle':    django_forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'hero_media_type':  django_forms.Select(attrs={'class': 'form-select', 'id': 'id_footer_hero_media_type'}),
            'hero_image':       django_forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'hero_image_alt':   django_forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Harshwal office exterior'}),
            'hero_video_url':   django_forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://www.youtube.com/embed/VIDEO_ID'}),
            'hero_video_file':  django_forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'hero_video_title': django_forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Privacy policy page hero video (for screen readers)'}),
            'hero_height':      django_forms.Select(attrs={'class': 'form-select'}),
            'meta_title':       django_forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Privacy Policy (max 70 chars)'}),
            'meta_description': django_forms.Textarea(attrs={'class': 'form-control', 'rows': 3,
                                                              'placeholder': 'SEO description shown in Google results (max 170 chars)'}),
        }


class FooterSectionForm(django_forms.ModelForm):
    class Meta:
        model  = FooterSection
        fields = [
            'title', 'description',
            'media_type', 'image', 'image_alt', 'video_url', 'video_file', 'video_title',
            'media_position', 'order',
        ]
        widgets = {
            'title':          django_forms.TextInput(attrs={'class': 'form-control'}),
            'description':    CKEditorUploadingWidget(config_name='news_body'),
            'media_type':     django_forms.Select(attrs={'class': 'form-select', 'id': 'id_footer_sec_media_type'}),
            'image':          django_forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'image_alt':      django_forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Alt text for this section image (for SEO & accessibility)'}),
            'video_url':      django_forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://www.youtube.com/embed/VIDEO_ID'}),
            'video_file':     django_forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'video_title':    django_forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Privacy policy section video (for screen readers)'}),
            'media_position': django_forms.Select(attrs={'class': 'form-select'}),
            'order':          django_forms.NumberInput(attrs={'class': 'form-control'}),
        }


# ── Hero Settings ──────────────────────────────────────────────────────────────

@staff_required
def footer_hero(request, page_type):
    page = FooterPage.get_or_create_page(page_type)
    if request.method == 'POST':
        form = FooterHeroForm(request.POST, request.FILES, instance=page)
        if form.is_valid():
            form.save()
            messages.success(request, 'Hero settings saved.')
            return redirect('admin_panel:footer_hero', page_type=page_type)
    else:
        form = FooterHeroForm(instance=page)
    return render(request, 'admin_panel/sections/footer_hero.html', {
        'form': form,
        'page': page,
        'page_type': page_type,
        'active': 'footer',
    })


# ── Section CRUD ───────────────────────────────────────────────────────────────

# Maps footer page_type → DynamicService.category value
_PAGE_TYPE_TO_DS_CATEGORY = {
    'auditing':   'auditing-assurance',
    'accounting': 'accounting-services',
    'tax':        'tax-services',
    'it':         'it-services',
}


@staff_required
def footer_section_list(request, page_type):
    page     = FooterPage.get_or_create_page(page_type)
    sections = page.sections.order_by('order', 'pk')

    # For service category pages show the DynamicServices that belong to this category
    sub_services = []
    ds_category = _PAGE_TYPE_TO_DS_CATEGORY.get(page_type)
    if ds_category:
        from dynamic_services.models import DynamicService
        sub_services = list(
            DynamicService.objects
            .filter(category=ds_category)
            .order_by('order', 'name')
        )

    return render(request, 'admin_panel/sections/footer_section_list.html', {
        'page':         page,
        'sections':     sections,
        'page_type':    page_type,
        'sub_services': sub_services,
        'active':       'footer',
    })


@staff_required
def footer_section_add(request, page_type):
    page = FooterPage.get_or_create_page(page_type)
    if request.method == 'POST':
        form = FooterSectionForm(request.POST, request.FILES)
        if form.is_valid():
            section      = form.save(commit=False)
            section.page = page
            section.save()
            messages.success(request, 'Section added.')
            return redirect('admin_panel:footer_section_list', page_type=page_type)
    else:
        form = FooterSectionForm()
    return render(request, 'admin_panel/sections/footer_section_form.html', {
        'form':       form,
        'page_title': f'Add Section — {page.get_page_type_display()}',
        'page_type':  page_type,
        'active':     'footer',
    })


@staff_required
def footer_section_edit(request, page_type, pk):
    section = get_object_or_404(FooterSection, pk=pk, page__page_type=page_type)
    if request.method == 'POST':
        form = FooterSectionForm(request.POST, request.FILES, instance=section)
        if form.is_valid():
            form.save()
            messages.success(request, 'Section updated.')
            return redirect('admin_panel:footer_section_list', page_type=page_type)
    else:
        form = FooterSectionForm(instance=section)
    return render(request, 'admin_panel/sections/footer_section_form.html', {
        'form':       form,
        'section':    section,
        'page_title': f'Edit — {section.title or "Section"}',
        'page_type':  page_type,
        'active':     'footer',
    })


@staff_required
def footer_section_delete(request, page_type, pk):
    section = get_object_or_404(FooterSection, pk=pk, page__page_type=page_type)
    if request.method == 'POST':
        section.delete()
        messages.success(request, 'Section deleted.')
        return redirect('admin_panel:footer_section_list', page_type=page_type)
    return render(request, 'admin_panel/sections/footer_section_delete.html', {
        'section':   section,
        'page_type': page_type,
        'active':    'footer',
    })
