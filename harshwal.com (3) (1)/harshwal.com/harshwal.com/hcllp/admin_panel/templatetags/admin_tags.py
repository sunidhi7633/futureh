from django import template

register = template.Library()


@register.simple_tag
def nav_active(active, name):
    return 'active' if active == name else ''
