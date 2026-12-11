from functools import wraps

from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import redirect
from django.urls import reverse

ROLE_GROUP_NAMES = ("Editors", "Moderators")


def has_content_permission(user, permission):
    if not user.is_authenticated or not user.is_active:
        return False
    if user.is_superuser or user.has_perm(permission):
        return True
    has_role_group = user.groups.filter(name__in=ROLE_GROUP_NAMES).exists()
    return user.is_staff and not has_role_group


def staff_required(permission):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            user = request.user
            if not user.is_authenticated:
                return redirect_to_login(
                    request.get_full_path(), login_url=reverse("login")
                )
            if not has_content_permission(user, permission):
                messages.error(request, "You do not have permission to manage this content.")
                return redirect("home")
            return view_func(request, *args, **kwargs)

        return _wrapped_view

    return decorator
