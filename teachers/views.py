from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from attendance.models import AttendanceRecord
from courses.models import Batch, Course, StudyMaterial
from fees.models import FeeRecord
from main.models import Announcement
from students.models import StudentProfile
from main.decorators import admin_required

from .decorators import teacher_required
from .forms import TeacherCreateForm, TeacherMaterialUploadForm, TeacherProfileForm
from .models import TeacherProfile


def teacher_list(request):
    teachers = TeacherProfile.objects.filter(is_featured=True).select_related("user")
    return render(request, "teachers/list.html", {"teachers": teachers})


@login_required
@teacher_required
def teacher_dashboard(request):
    teacher = request.user.teacher_profile
    batches = teacher.batches.select_related("course").prefetch_related("schedules")
    students = StudentProfile.objects.filter(assigned_batch__teacher=teacher).distinct()
    context = {
        "teacher": teacher,
        "courses_count": Course.objects.filter(batches__teacher=teacher).distinct().count(),
        "batches_count": batches.count(),
        "students_count": students.count(),
        "attendance_count": AttendanceRecord.objects.filter(student__assigned_batch__teacher=teacher).count(),
        "materials_count": StudyMaterial.objects.filter(batch__teacher=teacher).count(),
        "announcements": Announcement.objects.filter(is_active=True, audience__in=["all", "teachers"])[:5],
        "recent_students": students.select_related("user", "assigned_batch")[:8],
        "pending_fees": FeeRecord.objects.filter(student__assigned_batch__teacher=teacher, status__in=["Due", "Partial"]).count(),
        "batches": batches[:8],
    }
    return render(request, "teachers/dashboard.html", context)


@login_required
@teacher_required
def teacher_profile(request):
    teacher = request.user.teacher_profile
    if request.method == "POST":
        form = TeacherProfileForm(request.POST, request.FILES, instance=teacher)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated.")
            return redirect("teacher_profile")
    else:
        form = TeacherProfileForm(instance=teacher)
    return render(request, "teachers/profile.html", {"form": form, "teacher": teacher})


@login_required
@teacher_required
def upload_material(request):
    teacher = request.user.teacher_profile
    if request.method == "POST":
        form = TeacherMaterialUploadForm(teacher, request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "PDF material uploaded successfully.")
            return redirect("teacher_dashboard")
    else:
        form = TeacherMaterialUploadForm(teacher)
    return render(request, "teachers/upload_material.html", {"form": form, "teacher": teacher})


@admin_required
def manage_teachers(request):
    query = request.GET.get("q", "").strip()
    if request.method == "POST":
        form = TeacherCreateForm(request.POST, request.FILES)
        if form.is_valid():
            teacher = form.save()
            messages.success(request, f"Teacher account created for {teacher}.")
            return redirect("manage_teachers")
    else:
        form = TeacherCreateForm()
    teachers = TeacherProfile.objects.select_related("user")
    if query:
        teachers = teachers.filter(
            Q(user__username__icontains=query)
            | Q(user__first_name__icontains=query)
            | Q(user__last_name__icontains=query)
            | Q(user__email__icontains=query)
            | Q(specialization__icontains=query)
            | Q(phone__icontains=query)
        )
    return render(request, "teachers/manage.html", {"form": form, "teachers": teachers, "query": query})


@admin_required
def edit_teacher(request, teacher_id):
    query = request.GET.get("q", "").strip()
    teacher = get_object_or_404(TeacherProfile.objects.select_related("user"), pk=teacher_id)
    if request.method == "POST":
        form = TeacherProfileForm(request.POST, request.FILES, instance=teacher)
        if form.is_valid():
            form.save()
            messages.success(request, f"Teacher profile updated for {teacher}.")
            return redirect("manage_teachers")
    else:
        form = TeacherProfileForm(instance=teacher)
    teachers = TeacherProfile.objects.select_related("user")
    if query:
        teachers = teachers.filter(
            Q(user__username__icontains=query)
            | Q(user__first_name__icontains=query)
            | Q(user__last_name__icontains=query)
            | Q(user__email__icontains=query)
            | Q(specialization__icontains=query)
            | Q(phone__icontains=query)
        )
    return render(
        request,
        "teachers/manage.html",
        {
            "form": TeacherCreateForm(),
            "teachers": teachers,
            "edit_form": form,
            "editing_teacher": teacher,
            "query": query,
        },
    )


@admin_required
def delete_teacher(request, teacher_id):
    if request.method == "POST":
        teacher = get_object_or_404(TeacherProfile.objects.select_related("user"), pk=teacher_id)
        teacher_name = str(teacher)
        teacher.user.delete()
        messages.success(request, f"Teacher removed: {teacher_name}.")
    return redirect("manage_teachers")
