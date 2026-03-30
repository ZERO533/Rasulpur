from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from main.models import Announcement
from .decorators import student_required
from students.models import StudentResult


@login_required
@student_required
def dashboard(request):
    profile = request.user.student_profile
    attendance_records = profile.attendance_records.all()[:10]
    fee_records = profile.fee_records.all()[:10]
    enrolled_courses = profile.enrolled_courses.prefetch_related("schedules", "materials", "batches")
    batch_schedule = profile.assigned_batch.schedules.all() if profile.assigned_batch else []
    batch_materials = profile.assigned_batch.materials.all() if profile.assigned_batch else []
    notices = Announcement.objects.filter(is_active=True, audience__in=["all", "students"])[:8]
    results = StudentResult.objects.filter(student=profile)[:10]
    context = {
        "profile": profile,
        "attendance_records": attendance_records,
        "fee_records": fee_records,
        "enrolled_courses": enrolled_courses,
        "batch_schedule": batch_schedule,
        "batch_materials": batch_materials,
        "announcements": notices,
        "results": results,
    }
    return render(request, "students/dashboard.html", context)

# Create your views here.
