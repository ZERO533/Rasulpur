from django.contrib import admin

from .models import TeacherProfile


@admin.register(TeacherProfile)
class TeacherProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "specialization", "phone", "is_featured")
    list_filter = ("is_featured", "specialization")
    search_fields = ("user__username", "user__first_name", "user__last_name", "user__email", "specialization")
