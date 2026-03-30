from django.urls import path

from .forms import StudentLoginForm
from . import views

urlpatterns = [
    path("register/", views.register, name="register"),
    path(
        "login/",
        views.RoleAwareLoginView.as_view(
            authentication_form=StudentLoginForm,
        ),
        name="login",
    ),
    path("logout/", views.logout_view, name="logout"),
]
