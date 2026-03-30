from django import forms

from .models import AdmissionApplication, GalleryItem, Testimonial


class AdmissionApplicationForm(forms.ModelForm):
    class Meta:
        model = AdmissionApplication
        fields = ["name", "phone", "email", "course", "message"]
        widgets = {
            "message": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.instance.applicant_role = "student"

    def clean(self):
        cleaned_data = super().clean()
        course = cleaned_data.get("course")

        if not course:
            self.add_error("course", "Course is required for student applications.")
        return cleaned_data

    def save(self, commit=True):
        application = super().save(commit=False)
        application.applicant_role = "student"
        application.resume = None
        if commit:
            application.save()
        return application


class AdmissionStatusForm(forms.ModelForm):
    class Meta:
        model = AdmissionApplication
        fields = ["status"]


class GalleryItemForm(forms.ModelForm):
    class Meta:
        model = GalleryItem
        fields = ["title", "category", "image", "is_published"]


class TestimonialSubmissionForm(forms.ModelForm):
    class Meta:
        model = Testimonial
        fields = ["email", "course_name", "quote", "result", "photo"]
        widgets = {
            "quote": forms.Textarea(attrs={"rows": 4}),
        }

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip().lower()
        if Testimonial.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("A testimonial has already been submitted with this email.")
        return email
