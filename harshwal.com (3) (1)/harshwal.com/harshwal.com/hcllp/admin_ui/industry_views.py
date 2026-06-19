from __future__ import annotations

from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.core.cache import cache
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from industries.forms import BlockFormSet, FAQFormSet, IndustryForm, NewsFormSet, ProductFormSet
from industries.models import Industry


def _is_staff(user) -> bool:
    return bool(user and user.is_authenticated and (user.is_staff or user.is_superuser))


staff_required = user_passes_test(_is_staff, login_url="admin_panel:login")

_CACHE_KEY = "admin_sidebar_generic_services_v2"


def _bust_cache() -> None:
    cache.delete(_CACHE_KEY)


# ─── List ─────────────────────────────────────────────────────────────────────

@staff_required
def industry_list(request):
    qs = Industry.objects.order_by('order', 'name')

    q = request.GET.get('q', '').strip()
    group = request.GET.get('group', '')

    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(hero_title__icontains=q))
    if group:
        qs = qs.filter(group=group)

    paginator = Paginator(qs, 20)
    page_obj = paginator.get_page(request.GET.get('page', 1))

    return render(request, 'admin_panel/sections/industry_list.html', {
        'page_obj': page_obj,
        'q': q,
        'group': group,
        'group_choices': Industry.GROUP_CHOICES,
        'active': 'industries',
    })


# ─── Create ───────────────────────────────────────────────────────────────────

@staff_required
def industry_create(request):
    if request.method == 'POST':
        form       = IndustryForm(request.POST, request.FILES)
        block_fs   = BlockFormSet(request.POST, request.FILES, prefix='blocks')
        news_fs    = NewsFormSet(request.POST, request.FILES, prefix='news')
        product_fs = ProductFormSet(request.POST, request.FILES, prefix='products')
        faq_fs     = FAQFormSet(request.POST, request.FILES, prefix='faqs')

        if all([form.is_valid(), block_fs.is_valid(), news_fs.is_valid(),
                product_fs.is_valid(), faq_fs.is_valid()]):
            try:
                with transaction.atomic():
                    industry = form.save()
                    for fs in [block_fs, news_fs, product_fs, faq_fs]:
                        fs.instance = industry
                        fs.save()
            except IntegrityError:
                form.add_error(None, 'Industry could not be saved because the slug or another unique value already exists.')
                messages.error(request, 'Industry was not saved. Please review the errors below.')
            else:
                _bust_cache()
                messages.success(request, f'Industry "{industry.name}" created successfully.')
                return redirect('admin_panel:industry_list')
        else:
            messages.error(request, 'Industry was not saved. Please review the errors below.')
    else:
        form       = IndustryForm()
        block_fs   = BlockFormSet(prefix='blocks')
        news_fs    = NewsFormSet(prefix='news')
        product_fs = ProductFormSet(prefix='products')
        faq_fs     = FAQFormSet(prefix='faqs')

    return render(request, 'admin_panel/sections/industry_form.html', {
        'form':       form,
        'block_fs':   block_fs,
        'news_fs':    news_fs,
        'product_fs': product_fs,
        'faq_fs':     faq_fs,
        'page_title': 'Add New Industry',
        'active':     'industries',
    })


# ─── Edit ─────────────────────────────────────────────────────────────────────

@staff_required
def industry_edit(request, pk):
    industry = get_object_or_404(Industry, pk=pk)

    if request.method == 'POST':
        form       = IndustryForm(request.POST, request.FILES, instance=industry)
        block_fs   = BlockFormSet(request.POST, request.FILES, instance=industry, prefix='blocks')
        news_fs    = NewsFormSet(request.POST, request.FILES, instance=industry, prefix='news')
        product_fs = ProductFormSet(request.POST, request.FILES, instance=industry, prefix='products')
        faq_fs     = FAQFormSet(request.POST, request.FILES, instance=industry, prefix='faqs')

        if all([form.is_valid(), block_fs.is_valid(), news_fs.is_valid(),
                product_fs.is_valid(), faq_fs.is_valid()]):
            try:
                with transaction.atomic():
                    form.save()
                    block_fs.save()
                    news_fs.save()
                    product_fs.save()
                    faq_fs.save()
            except IntegrityError:
                form.add_error(None, 'Industry could not be saved because the slug or another unique value already exists.')
                messages.error(request, 'Industry was not saved. Please review the errors below.')
            else:
                _bust_cache()
                messages.success(request, f'Industry "{industry.name}" updated.')
                return redirect('admin_panel:industry_list')
        else:
            messages.error(request, 'Industry was not saved. Please review the errors below.')
    else:
        form       = IndustryForm(instance=industry)
        block_fs   = BlockFormSet(instance=industry, prefix='blocks')
        news_fs    = NewsFormSet(instance=industry, prefix='news')
        product_fs = ProductFormSet(instance=industry, prefix='products')
        faq_fs     = FAQFormSet(instance=industry, prefix='faqs')

    return render(request, 'admin_panel/sections/industry_form.html', {
        'form':       form,
        'block_fs':   block_fs,
        'news_fs':    news_fs,
        'product_fs': product_fs,
        'faq_fs':     faq_fs,
        'page_title': f'Edit — {industry.name}',
        'industry':   industry,
        'active':     'industries',
    })


# ─── Delete ───────────────────────────────────────────────────────────────────

@staff_required
def industry_delete(request, pk):
    industry = get_object_or_404(Industry, pk=pk)

    if request.method == 'POST':
        name = industry.name
        industry.delete()
        _bust_cache()
        messages.success(request, f'Industry "{name}" deleted.')
        return redirect('admin_panel:industry_list')

    return render(request, 'admin_panel/sections/industry_delete.html', {
        'industry': industry,
        'active': 'industries',
    })
