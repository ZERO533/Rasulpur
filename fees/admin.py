from django.contrib import admin

from .models import FeeRecord


@admin.register(FeeRecord)
class FeeRecordAdmin(admin.ModelAdmin):
    list_display = ("student_name", "amount", "status", "due_date", "paid_on", "receipt_number")
    list_filter = ("status", "due_date")
    search_fields = ("student_name", "student__user__username", "student__user__first_name", "student__user__last_name")

# Register your models here.
