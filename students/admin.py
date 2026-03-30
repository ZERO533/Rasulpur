from django.contrib import admin

from .models import StudentProfile, StudentResult


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone", "batch", "assigned_batch", "fees_status", "approved")
    list_filter = ("batch", "assigned_batch", "fees_status", "approved")
    search_fields = ("user__username", "user__first_name", "user__last_name", "phone")
    filter_horizontal = ("enrolled_courses",)


@admin.register(StudentResult)
class StudentResultAdmin(admin.ModelAdmin):
    list_display = ("student_name", "exam_name", "subject", "marks_obtained", "total_marks", "grade", "published_at")
    list_filter = ("exam_name", "published_at")
    search_fields = ("student_name", "student__user__username", "student__user__first_name", "student__user__last_name", "subject")

# Register your models here.
