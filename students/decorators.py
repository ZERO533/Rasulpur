from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect


def student_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated or not hasattr(request.user, "student_profile"):
            messages.error(request, "Student access is required for this page.")
            return redirect("login")
        return view_func(request, *args, **kwargs)

    return _wrapped_view
