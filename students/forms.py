from django import forms
from django.contrib.auth.models import User

from courses.models import Batch, Course
from students.models import StudentProfile


class StudentCreateForm(forms.ModelForm):
    username = forms.CharField(max_length=150)
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150, required=False)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)
    enrolled_courses = forms.ModelMultipleChoiceField(queryset=Course.objects.all(), required=False)
    assigned_batch = forms.ModelChoiceField(queryset=Batch.objects.select_related("course"), required=False)

    class Meta:
        model = StudentProfile
        fields = [
            "username",
            "first_name",
            "last_name",
            "email",
            "password",
            "phone",
            "batch",
            "assigned_batch",
            "fees_status",
            "approved",
            "enrolled_courses",
        ]

    def clean_username(self):
        username = self.cleaned_data["username"]
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("This username is already in use.")
        return username

    def clean_email(self):
        email = self.cleaned_data["email"]
        if User.objects.filter(email=email).exclude(email="").exists():
            raise forms.ValidationError("This email is already in use.")
        return email

    def save(self, commit=True):
        user = User(
            username=self.cleaned_data["username"],
            first_name=self.cleaned_data["first_name"],
            last_name=self.cleaned_data["last_name"],
            email=self.cleaned_data["email"],
            is_active=True,
        )
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
            profile, _ = StudentProfile.objects.get_or_create(user=user)
            profile.phone = self.cleaned_data["phone"]
            profile.batch = self.cleaned_data["batch"]
            profile.assigned_batch = self.cleaned_data["assigned_batch"]
            profile.fees_status = self.cleaned_data["fees_status"]
            profile.approved = self.cleaned_data["approved"]
            profile.save()
            profile.enrolled_courses.set(self.cleaned_data["enrolled_courses"])
            return profile
        return user
