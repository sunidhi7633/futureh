from django import template

from industries.models import Industry

register = template.Library()


@register.simple_tag
def get_industries_by_group(group):
    """Return active industries for a given group slug, ordered by order then name."""
    return Industry.objects.filter(group=group, is_active=True).order_by('order', 'name')


@register.simple_tag
def get_all_industries():
    """Return all active industries ordered by group, order, name."""
    return Industry.objects.filter(is_active=True).order_by('group', 'order', 'name')
