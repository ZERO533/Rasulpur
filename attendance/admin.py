from django.contrib import admin

from .models import AttendanceRecord


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ("student_name", "date", "status")
    list_filter = ("status", "date")
    search_fields = ("student_name", "student__user__username", "student__user__first_name", "student__user__last_name")

# Register your models here.
