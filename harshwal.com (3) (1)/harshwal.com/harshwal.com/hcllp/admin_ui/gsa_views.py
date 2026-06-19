from __future__ import annotations

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import get_object_or_404, redirect, render

from gsacontract.models import (
    GSAContractPeriod, GSAHeroSettings, GSALaborDetailField,
    GSALaborDetailGroup, GSAMainContent, GSAPricingCell,
    GSAPricingColumn, GSAPricingRow,
)


def _is_staff(user) -> bool:
    return bool(user and user.is_authenticated and (user.is_staff or user.is_superuser))


staff_required = user_passes_test(_is_staff, login_url="admin_panel:login")


# ── Forms ─────────────────────────────────────────────────────────────────────

class GSAHeroSettingsForm(forms.ModelForm):
    class Meta:
        model = GSAHeroSettings
        fields = '__all__'
        widgets = {
            'hero_title':       forms.TextInput(attrs={'class': 'form-control'}),
            'hero_media_type':  forms.Select(attrs={'class': 'form-select'}),
            'hero_image':       forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'hero_image_alt':   forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. GSA contract team meeting'}),
            'hero_video_url':   forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://www.youtube.com/embed/VIDEO_ID',
            }),
            'hero_video_file':  forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'hero_video_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. GSA contract page hero video (for screen readers)'}),
            'meta_title':       forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. GSA PSS Contract (max 70 chars)'}),
            'meta_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3,
                                                       'placeholder': 'SEO description shown in Google results (max 170 chars)'}),
        }


class GSAMainContentForm(forms.ModelForm):
    class Meta:
        model = GSAMainContent
        fields = '__all__'
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
        }


class GSALaborGroupForm(forms.ModelForm):
    class Meta:
        model = GSALaborDetailGroup
        fields = ['title', 'order']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class GSALaborFieldForm(forms.ModelForm):
    class Meta:
        model = GSALaborDetailField
        fields = ['field_name', 'field_value', 'order']
        widgets = {
            'field_name': forms.TextInput(attrs={'class': 'form-control'}),
            'order':      forms.NumberInput(attrs={'class': 'form-control'}),
            # field_value: RichTextUploadingField → CKEditor widget applied automatically
        }


# ── Hero ──────────────────────────────────────────────────────────────────────

@staff_required
def gsa_hero(request):
    obj = GSAHeroSettings.objects.first() or GSAHeroSettings()
    if request.method == 'POST':
        form = GSAHeroSettingsForm(request.POST, request.FILES, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Hero settings saved.')
            return redirect('admin_panel:gsa_hero')
    else:
        form = GSAHeroSettingsForm(instance=obj)
    return render(request, 'admin_panel/sections/gsa_hero.html', {
        'form': form, 'settings': obj, 'active': 'gsa',
    })


# ── Main Content ──────────────────────────────────────────────────────────────

@staff_required
def gsa_main_content(request):
    obj = GSAMainContent.objects.first() or GSAMainContent()
    if request.method == 'POST':
        form = GSAMainContentForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Main content saved.')
            return redirect('admin_panel:gsa_main_content')
    else:
        form = GSAMainContentForm(instance=obj)
    return render(request, 'admin_panel/sections/gsa_main_content.html', {
        'form': form, 'active': 'gsa',
    })


# ── Pricing Table ─────────────────────────────────────────────────────────────

@staff_required
def gsa_pricing(request):
    if request.method == 'POST':
        action = request.POST.get('action', '')

        if action == 'update_period':
            p = GSAContractPeriod.objects.first() or GSAContractPeriod()
            p.period_text = request.POST.get('period_text', p.period_text)
            p.save()
            messages.success(request, 'Contract period updated.')

        elif action == 'add_row':
            lc = request.POST.get('labor_category', '').strip()
            if lc:
                GSAPricingRow.objects.create(labor_category=lc, order=GSAPricingRow.objects.count())
                messages.success(request, f'Row "{lc}" added.')

        elif action == 'add_column':
            yl = request.POST.get('year_label', '').strip()
            if yl:
                GSAPricingColumn.objects.create(year_label=yl, order=GSAPricingColumn.objects.count())
                messages.success(request, f'Column "{yl}" added.')

        elif action == 'delete_row':
            GSAPricingRow.objects.filter(pk=request.POST.get('row_id')).delete()
            messages.success(request, 'Row deleted.')

        elif action == 'delete_column':
            GSAPricingColumn.objects.filter(pk=request.POST.get('col_id')).delete()
            messages.success(request, 'Column deleted.')

        elif action == 'save_prices':
            from decimal import Decimal, InvalidOperation
            from django.db import IntegrityError

            # Save SIN codes (one per row)
            for row in GSAPricingRow.objects.all():
                sin_val = request.POST.get(f'sin_codes_{row.pk}', '').strip()
                GSAPricingRow.objects.filter(pk=row.pk).update(sin_codes=sin_val)

            # Save prices — iterate POST keys directly, use integer FK lookups
            for key, raw in request.POST.items():
                if not key.startswith('cell_'):
                    continue
                # key format: cell_<row_pk>_<col_pk>
                # split into exactly 3 parts: ['cell', '<row_pk>', '<col_pk>']
                remainder = key[5:]  # strip 'cell_'
                sep = remainder.find('_')
                if sep == -1:
                    continue
                try:
                    row_pk = int(remainder[:sep])
                    col_pk = int(remainder[sep + 1:])
                    cleaned = raw.strip().replace('$', '').replace(',', '.')
                    price = Decimal(cleaned) if cleaned else Decimal('0')
                    GSAPricingCell.objects.update_or_create(
                        row_id=row_pk,
                        column_id=col_pk,
                        defaults={'price': price},
                    )
                except (ValueError, InvalidOperation, IntegrityError):
                    pass
            messages.success(request, 'All prices saved.')

        return redirect('admin_panel:gsa_pricing')

    period  = GSAContractPeriod.objects.first()
    rows    = GSAPricingRow.objects.order_by('order')
    columns = GSAPricingColumn.objects.order_by('order')

    matrix = []
    for row in rows:
        cells = []
        for col in columns:
            cell = GSAPricingCell.objects.filter(row=row, column=col).first()
            cells.append({'col': col, 'price': cell.price if cell else '0.00'})
        matrix.append({'row': row, 'cells': cells})

    return render(request, 'admin_panel/sections/gsa_pricing.html', {
        'period': period, 'rows': rows, 'columns': columns,
        'matrix': matrix, 'active': 'gsa',
    })


# ── Labor Category Groups ─────────────────────────────────────────────────────

@staff_required
def gsa_labor_list(request):
    groups = GSALaborDetailGroup.objects.prefetch_related('fields').order_by('order')
    return render(request, 'admin_panel/sections/gsa_labor_list.html', {
        'groups': groups, 'active': 'gsa',
    })


@staff_required
def gsa_labor_group_add(request):
    if request.method == 'POST':
        form = GSALaborGroupForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Group added.')
            return redirect('admin_panel:gsa_labor_list')
    else:
        form = GSALaborGroupForm()
    return render(request, 'admin_panel/sections/gsa_labor_group_form.html', {
        'form': form, 'page_title': 'Add Category Group', 'active': 'gsa',
    })


@staff_required
def gsa_labor_group_edit(request, pk):
    group = get_object_or_404(GSALaborDetailGroup, pk=pk)
    if request.method == 'POST':
        form = GSALaborGroupForm(request.POST, instance=group)
        if form.is_valid():
            form.save()
            messages.success(request, f'Group "{group.title}" updated.')
            return redirect('admin_panel:gsa_labor_list')
    else:
        form = GSALaborGroupForm(instance=group)
    return render(request, 'admin_panel/sections/gsa_labor_group_form.html', {
        'form': form, 'group': group,
        'page_title': f'Edit Group: {group.title}', 'active': 'gsa',
    })


@staff_required
def gsa_labor_group_delete(request, pk):
    group = get_object_or_404(GSALaborDetailGroup, pk=pk)
    if request.method == 'POST':
        title = group.title
        group.delete()
        messages.success(request, f'Group "{title}" and all its fields deleted.')
        return redirect('admin_panel:gsa_labor_list')
    return render(request, 'admin_panel/sections/gsa_labor_group_delete.html', {
        'group': group, 'active': 'gsa',
    })


# ── Labor Detail Fields ───────────────────────────────────────────────────────

@staff_required
def gsa_labor_field_add(request, group_pk):
    group = get_object_or_404(GSALaborDetailGroup, pk=group_pk)
    if request.method == 'POST':
        form = GSALaborFieldForm(request.POST)
        if form.is_valid():
            field = form.save(commit=False)
            field.group = group
            field.save()
            messages.success(request, f'Field "{field.field_name}" added.')
            return redirect('admin_panel:gsa_labor_list')
    else:
        form = GSALaborFieldForm()
    return render(request, 'admin_panel/sections/gsa_labor_field_form.html', {
        'form': form, 'group': group,
        'page_title': f'Add Field to: {group.title}', 'active': 'gsa',
    })


@staff_required
def gsa_labor_field_edit(request, pk):
    field = get_object_or_404(GSALaborDetailField, pk=pk)
    if request.method == 'POST':
        form = GSALaborFieldForm(request.POST, instance=field)
        if form.is_valid():
            form.save()
            messages.success(request, f'Field "{field.field_name}" updated.')
            return redirect('admin_panel:gsa_labor_list')
    else:
        form = GSALaborFieldForm(instance=field)
    return render(request, 'admin_panel/sections/gsa_labor_field_form.html', {
        'form': form, 'field': field, 'group': field.group,
        'page_title': f'Edit Field: {field.field_name}', 'active': 'gsa',
    })


@staff_required
def gsa_labor_field_delete(request, pk):
    field = get_object_or_404(GSALaborDetailField, pk=pk)
    if request.method == 'POST':
        name = field.field_name
        field.delete()
        messages.success(request, f'Field "{name}" deleted.')
        return redirect('admin_panel:gsa_labor_list')
    return render(request, 'admin_panel/sections/gsa_labor_field_delete.html', {
        'field': field, 'active': 'gsa',
    })
