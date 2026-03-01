from django import template

register = template.Library()
from django import template
register = template.Library()

@register.filter
def dict_get(d, key):
    return d.get(key, '')

@register.filter
def is_list(value):
    return isinstance(value, list)
