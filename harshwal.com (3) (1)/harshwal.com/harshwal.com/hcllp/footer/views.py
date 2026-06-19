from django.shortcuts import get_object_or_404, render

from .models import FooterPage

_PAGE_TYPE_TO_DS_CATEGORY = {
    'auditing':   'auditing-assurance',
    'accounting': 'accounting-services',
    'tax':        'tax-services',
    'it':         'it-services',
}


def footer_page(request, page_type):
    page = get_object_or_404(FooterPage, page_type=page_type)
    sections = page.sections.order_by('order', 'pk')

    sub_services = []
    ds_category = _PAGE_TYPE_TO_DS_CATEGORY.get(page_type)
    if ds_category:
        from dynamic_services.models import DynamicService
        sub_services = list(
            DynamicService.objects
            .filter(category=ds_category, is_active=True)
            .order_by('order', 'name')
        )

    return render(request, 'footer/footer_page.html', {
        'page':         page,
        'sections':     sections,
        'sub_services': sub_services,
    })
