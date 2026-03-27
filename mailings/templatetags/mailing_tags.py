from django import template
from mailings.mixins import is_manager

register = template.Library()


@register.filter
def user_is_manager(user):
    return is_manager(user)
