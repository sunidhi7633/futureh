from __future__ import annotations

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from team.models import DriveSectionSettings, TeamBottomGridItem, TeamMember, TeamPageSettings


def _is_staff(user) -> bool:
    return bool(user and user.is_authenticated and (user.is_staff or user.is_superuser))


staff_required = user_passes_test(_is_staff, login_url="admin_panel:login")


# ── Forms ─────────────────────────────────────────────────────────────────────

class TeamPageSettingsForm(forms.ModelForm):
    class Meta:
        model = TeamPageSettings
        fields = '__all__'
        widgets = {
            'hero_title':       forms.TextInput(attrs={'class': 'form-control'}),
            'hero_subtitle':    forms.TextInput(attrs={'class': 'form-control'}),
            'hero_media_type':  forms.Select(attrs={'class': 'form-select'}),
            'hero_image':       forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'hero_image_alt':   forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Harshwal team gathered for a meeting'}),
            'hero_video_url':   forms.URLInput(attrs={'class': 'form-control',
                                                       'placeholder': 'https://www.youtube.com/embed/VIDEO_ID'}),
            'hero_video_file':  forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'hero_video_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Meet the Harshwal team video (for screen readers)'}),
            # SEO
            'meta_title':       forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Our Team (max 70 chars)'}),
            'meta_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'SEO description shown in Google results (max 170 chars)'}),
        }


class TeamMemberForm(forms.ModelForm):
    class Meta:
        model = TeamMember
        fields = ['name', 'position', 'description', 'image', 'image_alt', 'order', 'is_active']
        widgets = {
            'name':      forms.TextInput(attrs={'class': 'form-control'}),
            'position':  forms.TextInput(attrs={'class': 'form-control'}),
            # description uses RichTextUploadingField → CKEditor widget applied automatically
            'image':     forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'image_alt': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Jane Doe, Senior Audit Manager at Harshwal & Company LLP'}),
            'order':     forms.NumberInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class TeamBottomGridItemForm(forms.ModelForm):
    class Meta:
        model = TeamBottomGridItem
        fields = '__all__'
        widgets = {
            'icon':        forms.TextInput(attrs={'class': 'form-control',
                                                   'placeholder': 'fas fa-star'}),
            'title':       forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'order':       forms.NumberInput(attrs={'class': 'form-control'}),
        }


class DriveSectionSettingsForm(forms.ModelForm):
    class Meta:
        model = DriveSectionSettings
        fields = '__all__'
        widgets = {
            'section_title':    forms.TextInput(attrs={'class': 'form-control'}),
            'section_subtitle': forms.TextInput(attrs={'class': 'form-control'}),
            'cta_heading':      forms.TextInput(attrs={'class': 'form-control'}),
            'cta_text':         forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'cta_button_label': forms.TextInput(attrs={'class': 'form-control'}),
            'cta_button_link':  forms.TextInput(attrs={'class': 'form-control',
                                                        'placeholder': '/careers/'}),
        }


# ── Hero Settings ─────────────────────────────────────────────────────────────

@staff_required
def team_hero(request):
    settings_obj = TeamPageSettings.objects.first()
    if not settings_obj:
        settings_obj = TeamPageSettings()
    if request.method == 'POST':
        form = TeamPageSettingsForm(request.POST, request.FILES, instance=settings_obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Team hero settings saved.')
            return redirect('admin_panel:team_hero')
    else:
        form = TeamPageSettingsForm(instance=settings_obj)
    return render(request, 'admin_panel/sections/team_hero.html', {
        'form': form,
        'settings': settings_obj,
        'active': 'team',
    })


# ── Team Members ──────────────────────────────────────────────────────────────

@staff_required
def team_member_list(request):
    qs       = TeamMember.objects.order_by('order')
    paginator = Paginator(qs, 20)
    page_obj  = paginator.get_page(request.GET.get('page', 1))
    return render(request, 'admin_panel/sections/team_member_list.html', {
        'page_obj': page_obj,
        'active': 'team',
    })


@staff_required
def team_member_add(request):
    if request.method == 'POST':
        form = TeamMemberForm(request.POST, request.FILES)
        if form.is_valid():
            member = form.save()
            messages.success(request, f'Team member "{member.name}" added.')
            return redirect('admin_panel:team_member_list')
    else:
        form = TeamMemberForm()
    return render(request, 'admin_panel/sections/team_member_form.html', {
        'form': form,
        'page_title': 'Add Team Member',
        'active': 'team',
    })


@staff_required
def team_member_edit(request, pk):
    member = get_object_or_404(TeamMember, pk=pk)
    if request.method == 'POST':
        form = TeamMemberForm(request.POST, request.FILES, instance=member)
        if form.is_valid():
            form.save()
            messages.success(request, f'Team member "{member.name}" updated.')
            return redirect('admin_panel:team_member_list')
    else:
        form = TeamMemberForm(instance=member)
    return render(request, 'admin_panel/sections/team_member_form.html', {
        'form': form,
        'member': member,
        'page_title': 'Edit Team Member',
        'active': 'team',
    })


@staff_required
def team_member_delete(request, pk):
    member = get_object_or_404(TeamMember, pk=pk)
    if request.method == 'POST':
        name = member.name
        member.delete()
        messages.success(request, f'Team member "{name}" deleted.')
        return redirect('admin_panel:team_member_list')
    return render(request, 'admin_panel/sections/team_member_delete.html', {
        'member': member,
        'active': 'team',
    })


# ── Bottom Grid Items ─────────────────────────────────────────────────────────

@staff_required
def team_grid_list(request):
    items = TeamBottomGridItem.objects.order_by('order')
    return render(request, 'admin_panel/sections/team_grid_list.html', {
        'items': items,
        'active': 'team',
    })


@staff_required
def team_grid_add(request):
    if request.method == 'POST':
        form = TeamBottomGridItemForm(request.POST)
        if form.is_valid():
            item = form.save()
            messages.success(request, f'Card "{item.title}" added.')
            return redirect('admin_panel:team_grid_list')
    else:
        form = TeamBottomGridItemForm()
    return render(request, 'admin_panel/sections/team_grid_form.html', {
        'form': form,
        'page_title': 'Add Card',
        'active': 'team',
    })


@staff_required
def team_grid_edit(request, pk):
    item = get_object_or_404(TeamBottomGridItem, pk=pk)
    if request.method == 'POST':
        form = TeamBottomGridItemForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, f'Card "{item.title}" updated.')
            return redirect('admin_panel:team_grid_list')
    else:
        form = TeamBottomGridItemForm(instance=item)
    return render(request, 'admin_panel/sections/team_grid_form.html', {
        'form': form,
        'item': item,
        'page_title': 'Edit Card',
        'active': 'team',
    })


@staff_required
def team_grid_delete(request, pk):
    item = get_object_or_404(TeamBottomGridItem, pk=pk)
    if request.method == 'POST':
        title = item.title
        item.delete()
        messages.success(request, f'Card "{title}" deleted.')
        return redirect('admin_panel:team_grid_list')
    return render(request, 'admin_panel/sections/team_grid_delete.html', {
        'item': item,
        'active': 'team',
    })


# ── Drive Section Settings ────────────────────────────────────────────────────

@staff_required
def drive_section_settings(request):
    obj = DriveSectionSettings.get_settings()
    if request.method == 'POST':
        form = DriveSectionSettingsForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Drive section settings saved.')
            return redirect('admin_panel:drive_section_settings')
    else:
        form = DriveSectionSettingsForm(instance=obj)
    return render(request, 'admin_panel/sections/team_drive_settings.html', {
        'form': form,
        'active': 'team',
    })
