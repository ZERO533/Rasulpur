from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect


def teacher_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        user = request.user
        is_teacher = user.is_authenticated and (
            hasattr(user, "teacher_profile") or user.groups.filter(name="Teachers").exists()
        )
        if not is_teacher:
            messages.error(request, "Teacher access is required for this page.")
            return redirect("login")
        return view_func(request, *args, **kwargs)

    return _wrapped_view
