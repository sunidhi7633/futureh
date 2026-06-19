from django.core.cache import cache


def rfp_form_context(_request):
    """Provide a blank RFP form on every page so the modal renders its fields."""
    from core.forms import RFPSubmissionForm
    return {'rfp_form': RFPSubmissionForm()}


def site_globals(request):
    """Inject footer and service-menu globals across templates."""
    cached = cache.get('site_globals_v1')
    if cached is not None:
        return cached
    try:
        from core.models import SiteSetting, ServicePage
        setting = SiteSetting.objects.first()
        year = setting.footer_year if setting else '2026'
        service_pages = list(
            ServicePage.objects.filter(is_active=True)
            .order_by('order', 'name')
            .values('name', 'slug')
        )
    except Exception:
        year = '2026'
        service_pages = []
    payload = {'footer_year': year, 'all_services': service_pages}
    cache.set('site_globals_v1', payload, 300)
    # Keep individual keys for cache invalidation in signals.py
    cache.set('footer_year', year, 300)
    cache.set('navbar_service_pages', service_pages, 300)
    return payload
