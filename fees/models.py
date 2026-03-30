from django.db import models

from students.models import StudentProfile


class FeeRecord(models.Model):
    STATUS_CHOICES = [
        ("Paid", "Paid"),
        ("Due", "Due"),
        ("Partial", "Partial"),
    ]

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="fee_records")
    student_name = models.CharField(max_length=150, editable=False, db_index=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Due")
    due_date = models.DateField()
    paid_on = models.DateField(blank=True, null=True)
    receipt_number = models.CharField(max_length=80, blank=True)
    receipt_file = models.FileField(upload_to="fee_receipts/", blank=True)
    remarks = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["due_date", "student_name"]

    def __str__(self):
        return f"{self.student_name} - {self.amount} - {self.status}"

    def save(self, *args, **kwargs):
        self.student_name = str(self.student)
        super().save(*args, **kwargs)

# Create your models here.
