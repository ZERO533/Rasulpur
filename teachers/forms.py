from django import forms
from django.contrib.auth.models import User

from courses.models import Batch, StudyMaterial

from .models import TeacherProfile


class TeacherCreateForm(forms.ModelForm):
    username = forms.CharField(max_length=150)
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150, required=False)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = TeacherProfile
        fields = ["username", "first_name", "last_name", "email", "password", "specialization", "phone", "bio", "photo", "is_featured"]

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
            is_staff=True,
        )
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
            teacher = TeacherProfile.objects.create(
                user=user,
                specialization=self.cleaned_data["specialization"],
                phone=self.cleaned_data["phone"],
                bio=self.cleaned_data["bio"],
                photo=self.cleaned_data["photo"],
                is_featured=self.cleaned_data["is_featured"],
            )
            return teacher
        return user


class TeacherProfileForm(forms.ModelForm):
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150, required=False)
    email = forms.EmailField()

    class Meta:
        model = TeacherProfile
        fields = ["first_name", "last_name", "email", "specialization", "phone", "bio", "photo", "is_featured"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields["first_name"].initial = self.instance.user.first_name
            self.fields["last_name"].initial = self.instance.user.last_name
            self.fields["email"].initial = self.instance.user.email

    def save(self, commit=True):
        teacher = super().save(commit=False)
        teacher.user.first_name = self.cleaned_data["first_name"]
        teacher.user.last_name = self.cleaned_data["last_name"]
        teacher.user.email = self.cleaned_data["email"]
        if commit:
            teacher.user.save()
            teacher.save()
        return teacher


class TeacherMaterialUploadForm(forms.ModelForm):
    batch = forms.ModelChoiceField(queryset=Batch.objects.none())

    class Meta:
        model = StudyMaterial
        fields = ["batch", "title", "description", "file"]

    def __init__(self, teacher, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.teacher = teacher
        self.fields["batch"].queryset = Batch.objects.filter(teacher=teacher).select_related("course")

    def save(self, commit=True):
        material = super().save(commit=False)
        material.course = material.batch.course
        if commit:
            material.save()
        return material

    def clean_file(self):
        uploaded = self.cleaned_data["file"]
        if uploaded and not uploaded.name.lower().endswith(".pdf"):
            raise forms.ValidationError("Only PDF files are allowed.")
        return uploaded
