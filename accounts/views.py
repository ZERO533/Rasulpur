from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render
from django.urls import reverse_lazy

from .forms import StudentRegistrationForm


class RoleAwareLoginView(LoginView):
    template_name = "accounts/login.html"
    redirect_authenticated_user = True

    def get_success_url(self):
        user = self.request.user
        role = self.request.POST.get("role")
        if role == "admin" and user.is_staff:
            return reverse_lazy("staff_dashboard")
        if role == "teacher" and (hasattr(user, "teacher_profile") or user.groups.filter(name="Teachers").exists()):
            return reverse_lazy("teacher_dashboard")
        if role == "student" and hasattr(user, "student_profile"):
            return reverse_lazy("student_dashboard")
        if hasattr(user, "teacher_profile") or user.groups.filter(name="Teachers").exists():
            return reverse_lazy("teacher_dashboard")
        if hasattr(user, "student_profile"):
            return reverse_lazy("student_dashboard")
        if user.is_staff:
            return reverse_lazy("staff_dashboard")
        return reverse_lazy("home")


def register(request):
    if request.method == "POST":
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Your account has been created.")
            return redirect("student_dashboard")
    else:
        form = StudentRegistrationForm()
    return render(request, "accounts/register.html", {"form": form})


def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect("home")

# Create your views here.
