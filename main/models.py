from django.db import models

from courses.models import Course


class AdmissionApplication(models.Model):
    ROLE_CHOICES = [
        ("student", "Student"),
        ("teacher", "Teacher"),
    ]
    STATUS_CHOICES = [
        ("Pending", "Pending"),
        ("Approved", "Approved"),
        ("Rejected", "Rejected"),
    ]

    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    applicant_role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="student")
    course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, blank=True, related_name="applications")
    message = models.TextField(blank=True)
    resume = models.FileField(upload_to="applications/resumes/", blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Pending")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} - {self.course or 'No course'}"


class Announcement(models.Model):
    AUDIENCE_CHOICES = [
        ("all", "All"),
        ("students", "Students"),
        ("teachers", "Teachers"),
        ("admins", "Admins"),
    ]
    CATEGORY_CHOICES = [
        ("general", "General"),
        ("exam", "Exam Date"),
        ("vacation", "Vacation"),
        ("result", "Result"),
    ]

    title = models.CharField(max_length=150)
    body = models.TextField()
    audience = models.CharField(max_length=20, choices=AUDIENCE_CHOICES, default="all")
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="general")
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class Testimonial(models.Model):
    submitted_by = models.ForeignKey(
        "students.StudentProfile",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="testimonials",
    )
    student_name = models.CharField(max_length=120)
    email = models.EmailField(blank=True, null=True, unique=True)
    course_name = models.CharField(max_length=120)
    quote = models.TextField()
    result = models.CharField(max_length=120, blank=True)
    photo = models.ImageField(upload_to="testimonials/", blank=True, null=True)
    is_approved = models.BooleanField(default=False)
    featured = models.BooleanField(default=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-submitted_at", "student_name"]

    def __str__(self):
        return self.student_name


class SiteContent(models.Model):
    site_name = models.CharField(max_length=120, default="Rasulpur Institute")
    home_hero_image = models.ImageField(upload_to="site/home/", blank=True, null=True)
    history_image = models.ImageField(upload_to="site/history/", blank=True, null=True)
    history_image_two = models.ImageField(upload_to="site/history/", blank=True, null=True)
    history_image_three = models.ImageField(upload_to="site/history/", blank=True, null=True)

    class Meta:
        verbose_name = "Site Content"
        verbose_name_plural = "Site Content"

    def __str__(self):
        return self.site_name


class GalleryItem(models.Model):
    title = models.CharField(max_length=150)
    category = models.CharField(max_length=80)
    image = models.ImageField(upload_to="gallery/")
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

# Create your models here.
