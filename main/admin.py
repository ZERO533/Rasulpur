from django.contrib import admin

from .models import AdmissionApplication, Announcement, GalleryItem, SiteContent, Testimonial


@admin.register(AdmissionApplication)
class AdmissionApplicationAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "email", "course", "status", "created_at")
    list_filter = ("status", "course")
    search_fields = ("name", "phone", "email")


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ("title", "audience", "category", "created_at", "is_active")
    list_filter = ("is_active", "audience", "category")


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ("student_name", "email", "course_name", "submitted_by", "is_approved", "featured", "submitted_at")
    list_filter = ("is_approved", "featured", "course_name")
    search_fields = ("student_name", "email", "course_name", "quote", "submitted_by__user__username")
    readonly_fields = ("submitted_by", "submitted_at")

    def has_add_permission(self, request):
        return False


@admin.register(SiteContent)
class SiteContentAdmin(admin.ModelAdmin):
    list_display = ("site_name",)


@admin.register(GalleryItem)
class GalleryItemAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "is_published", "created_at")
    list_filter = ("is_published", "category")
    search_fields = ("title", "category")

# Register your models here.
