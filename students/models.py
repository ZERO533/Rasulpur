from django.conf import settings
from django.db import models

from courses.models import Batch, Course


class StudentProfile(models.Model):
    FEE_STATUS_CHOICES = [
        ("Paid", "Paid"),
        ("Partial", "Partial"),
        ("Due", "Due"),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="student_profile")
    phone = models.CharField(max_length=20)
    enrolled_courses = models.ManyToManyField(Course, blank=True, related_name="students")
    batch = models.CharField(max_length=20, choices=Course.BATCH_CHOICES, default="Morning")
    assigned_batch = models.ForeignKey(Batch, on_delete=models.SET_NULL, null=True, blank=True, related_name="students")
    admission_date = models.DateField(auto_now_add=True)
    fees_status = models.CharField(max_length=20, choices=FEE_STATUS_CHOICES, default="Due")
    approved = models.BooleanField(default=False)

    class Meta:
        ordering = ["user__first_name", "user__username"]

    def __str__(self):
        full_name = self.user.get_full_name().strip()
        return full_name or self.user.username


class StudentResult(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="results")
    student_name = models.CharField(max_length=150, editable=False, db_index=True)
    exam_name = models.CharField(max_length=120)
    subject = models.CharField(max_length=120)
    marks_obtained = models.DecimalField(max_digits=6, decimal_places=2)
    total_marks = models.DecimalField(max_digits=6, decimal_places=2)
    grade = models.CharField(max_length=10, blank=True)
    remarks = models.CharField(max_length=255, blank=True)
    published_at = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ["-published_at", "student_name", "exam_name", "subject"]

    def __str__(self):
        return f"{self.student_name} - {self.exam_name} - {self.subject}"

    def save(self, *args, **kwargs):
        self.student_name = str(self.student)
        super().save(*args, **kwargs)

# Create your models here.
