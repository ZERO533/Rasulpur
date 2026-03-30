from django.db import models

from students.models import StudentProfile


class AttendanceRecord(models.Model):
    STATUS_CHOICES = [
        ("Present", "Present"),
        ("Absent", "Absent"),
        ("Late", "Late"),
    ]

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="attendance_records")
    student_name = models.CharField(max_length=150, editable=False, db_index=True)
    date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    note = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["-date", "student_name"]
        unique_together = ("student", "date")

    def __str__(self):
        return f"{self.student_name} - {self.date} - {self.status}"

    def save(self, *args, **kwargs):
        self.student_name = str(self.student)
        super().save(*args, **kwargs)

# Create your models here.
