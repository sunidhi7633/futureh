from __future__ import annotations

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from core.models import News, NewsPageSettings


def _is_staff(user) -> bool:
    return bool(user and user.is_authenticated and (user.is_staff or user.is_superuser))


staff_required = user_passes_test(_is_staff, login_url="admin_panel:login")


# ── Forms ─────────────────────────────────────────

class NewsForm(forms.ModelForm):
    class Meta:
        model = News
        fields = ['title', 'description', 'content', 'image', 'image_alt', 'link', 'date', 'is_active', 'order', 'meta_title', 'meta_description']
        widgets = {
            'title':            forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'News headline…'}),
            'description':      forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Short excerpt shown on the grid card…'}),
            # content uses CKEditor widget automatically from RichTextUploadingField
            'image':            forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'image_alt':        forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Team discussing audit strategy (for screen readers & Google)'}),
            'link':             forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://…'}),
            'date':             forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'order':            forms.NumberInput(attrs={'class': 'form-control'}),
            'is_active':        forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'meta_title':       forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Key Audit Updates for 2025 (max 70 chars)'}),
            'meta_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'SEO description shown in Google results (max 170 chars)'}),
        }


class NewsPageSettingsForm(forms.ModelForm):
    class Meta:
        model = NewsPageSettings
        fields = ['hero_title', 'hero_subtitle', 'hero_height',
                  'hero_media_type', 'hero_background', 'hero_background_alt', 'hero_video_file', 'hero_video_url', 'hero_video_title',
                  'meta_title', 'meta_description']
        widgets = {
            'hero_title':           forms.TextInput(attrs={'class': 'form-control'}),
            'hero_subtitle':        forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'hero_background':      forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'hero_background_alt':  forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. News & Insights hero background (for screen readers & SEO)'}),
            'hero_height':          forms.Select(attrs={'class': 'form-select'}),
            'hero_media_type':      forms.Select(attrs={'class': 'form-select'}),
            'hero_video_file':      forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'hero_video_url':       forms.URLInput(attrs={'class': 'form-control',
                                                          'placeholder': 'https://www.youtube.com/embed/VIDEO_ID'}),
            'hero_video_title':     forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. News & Insights page hero video (for screen readers)'}),
            'meta_title':           forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. News & Insights (max 70 chars)'}),
            'meta_description':     forms.Textarea(attrs={'class': 'form-control', 'rows': 3,
                                                          'placeholder': 'SEO description shown in Google results (max 170 chars)'}),
        }


# ── News CRUD ─────────────────────────────────────────────────────────────────

@staff_required
def news_list(request):
    qs = News.objects.order_by('-date', 'order')
    q  = request.GET.get('q', '').strip()
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q))

    paginator = Paginator(qs, 20)
    page_obj  = paginator.get_page(request.GET.get('page', 1))

    return render(request, 'admin_panel/sections/news_list.html', {
        'page_obj': page_obj,
        'q': q,
        'active': 'news',
    })


@staff_required
def news_create(request):
    if request.method == 'POST':
        form = NewsForm(request.POST, request.FILES)
        if form.is_valid():
            article = form.save()
            messages.success(request, f'News article "{article.title}" created.')
            return redirect('admin_panel:news_list')
    else:
        form = NewsForm()

    return render(request, 'admin_panel/sections/news_form.html', {
        'form': form,
        'page_title': 'Add News Article',
        'active': 'news',
    })


@staff_required
def news_edit(request, pk):
    article = get_object_or_404(News, pk=pk)

    if request.method == 'POST':
        form = NewsForm(request.POST, request.FILES, instance=article)
        if form.is_valid():
            form.save()
            messages.success(request, f'News article "{article.title}" updated.')
            return redirect('admin_panel:news_list')
    else:
        form = NewsForm(instance=article)

    return render(request, 'admin_panel/sections/news_form.html', {
        'form': form,
        'article': article,
        'page_title': f'Edit — {article.title}',
        'active': 'news',
    })


@staff_required
def news_delete(request, pk):
    article = get_object_or_404(News, pk=pk)

    if request.method == 'POST':
        title = article.title
        article.delete()
        messages.success(request, f'News article "{title}" deleted.')
        return redirect('admin_panel:news_list')

    return render(request, 'admin_panel/sections/news_delete.html', {
        'article': article,
        'active': 'news',
    })


# ── News Page Settings (hero) ─────────────────────────────────────────────────

@staff_required
def news_settings(request):
    settings = NewsPageSettings.get_settings()

    if request.method == 'POST':
        form = NewsPageSettingsForm(request.POST, request.FILES, instance=settings)
        if form.is_valid():
            form.save()
            messages.success(request, 'News page settings saved.')
            return redirect('admin_panel:news_settings')
    else:
        form = NewsPageSettingsForm(instance=settings)

    return render(request, 'admin_panel/sections/news_settings.html', {
        'form': form,
        'settings': settings,
        'active': 'news',
    })
