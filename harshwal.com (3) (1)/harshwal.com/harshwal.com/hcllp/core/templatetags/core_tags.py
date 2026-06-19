from django import template
from django.core.cache import cache

register = template.Library()

CACHE_TIMEOUT = 3600


@register.simple_tag
def get_footer_year():
    """Return footer year from SiteSetting, cached for 1 hour. Cleared by core.signals on save."""
    cached = cache.get('footer_year')
    if cached is not None:
        return cached
    try:
        from core.models import SiteSetting
        setting = SiteSetting.objects.first()
        year = setting.footer_year if setting else '2026'
    except Exception:
        year = '2026'
    cache.set('footer_year', year, CACHE_TIMEOUT)
    return year
