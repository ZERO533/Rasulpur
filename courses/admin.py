from django.contrib import admin

from .models import Batch, ClassSchedule, Course, StudyMaterial


class BatchInline(admin.TabularInline):
    model = Batch
    extra = 1


class ClassScheduleInline(admin.TabularInline):
    model = ClassSchedule
    extra = 1


class StudyMaterialInline(admin.TabularInline):
    model = StudyMaterial
    extra = 1


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("name", "duration", "fees", "level", "batch")
    list_filter = ("level", "batch")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)
    inlines = [BatchInline, ClassScheduleInline, StudyMaterialInline]


@admin.register(Batch)
class BatchAdmin(admin.ModelAdmin):
    list_display = ("name", "course", "teacher", "session", "room", "status")
    list_filter = ("session", "status", "course")
    search_fields = ("name", "course__name", "teacher__user__first_name", "teacher__user__last_name")


@admin.register(ClassSchedule)
class ClassScheduleAdmin(admin.ModelAdmin):
    list_display = ("title", "course", "batch", "day", "start_time", "end_time", "room")
    list_filter = ("course", "batch", "day")


@admin.register(StudyMaterial)
class StudyMaterialAdmin(admin.ModelAdmin):
    list_display = ("title", "course", "batch", "uploaded_at")
    list_filter = ("course", "batch")

# Register your models here.
