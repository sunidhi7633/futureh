from django.shortcuts import render, get_object_or_404
from django.template.loader import select_template

from .models import Industry


def industry_detail(request, slug):
    industry = get_object_or_404(Industry, slug=slug, is_active=True)
    template_name = select_template([
        f'industries/pages/{industry.slug}.html',
        'industries/industry_detail.html',
    ]).template.name
    return render(request, template_name, {
        'industry': industry,
        'blocks':     industry.blocks.all(),
        'news_items': industry.news_items.all(),
        'products':   industry.products.all(),
        'faqs':       industry.faqs.all(),
    })
