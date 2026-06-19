from django.shortcuts import render
from .models import CareerPageSettings, CareerRichContent, CareerSliderItem, CareerWhyItem, CareerJob


def careers_page(request):
    settings_obj = CareerPageSettings.objects.first()
    rich_sections = CareerRichContent.objects.all()
    slider_items = CareerSliderItem.objects.all()
    why_items = CareerWhyItem.objects.all()
    jobs = CareerJob.objects.filter(is_active=True).order_by('order')
    return render(request, 'careers/careers.html', {
        'settings': settings_obj,
        'rich_sections': rich_sections,
        'slider_items': slider_items,
        'why_items': why_items,
        'jobs': jobs,
    })
