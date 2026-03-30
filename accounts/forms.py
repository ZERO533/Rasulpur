from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError

from students.models import StudentProfile


class StudentRegistrationForm(UserCreationForm):
    email = forms.EmailField()
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150, required=False)
    phone = forms.CharField(max_length=20)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name", "email", "phone")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        if commit:
            user.save()
            profile, _ = StudentProfile.objects.get_or_create(user=user)
            profile.phone = self.cleaned_data["phone"]
            profile.save()
        return user


class StudentLoginForm(AuthenticationForm):
    ROLE_CHOICES = [
        ("student", "Student"),
        ("teacher", "Teacher"),
        ("admin", "Admin"),
    ]

    username = forms.CharField(
        label="Username or Email",
        widget=forms.TextInput(attrs={"autofocus": True}),
    )
    role = forms.ChoiceField(choices=ROLE_CHOICES)

    def clean_username(self):
        identifier = self.cleaned_data["username"].strip()
        if "@" in identifier:
            user = User.objects.filter(email__iexact=identifier).first()
            if user:
                return user.username
        return identifier

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        role = self.cleaned_data.get("role")
        if role == "admin" and not user.is_staff:
            raise ValidationError("This account does not have admin access.", code="invalid_role")
        if role == "teacher" and not (hasattr(user, "teacher_profile") or user.groups.filter(name="Teachers").exists()):
            raise ValidationError("This account is not registered as a teacher.", code="invalid_role")
        if role == "student" and not hasattr(user, "student_profile"):
            raise ValidationError("This account is not registered as a student.", code="invalid_role")
