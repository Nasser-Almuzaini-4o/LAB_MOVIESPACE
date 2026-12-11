from django import template

from accounts.decorators import has_content_permission

register = template.Library()
register.filter("can_manage", has_content_permission)
