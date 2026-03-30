from django.contrib import messages
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from attendance.models import AttendanceRecord
from courses.models import Batch, Course
from fees.models import FeeRecord
from students.models import StudentProfile
from teachers.models import TeacherProfile

from .decorators import admin_required
from .forms import AdmissionApplicationForm, AdmissionStatusForm, GalleryItemForm, TestimonialSubmissionForm
from .models import AdmissionApplication, Announcement, GalleryItem, SiteContent, Testimonial
from students.forms import StudentCreateForm


def home(request):
    courses = Course.objects.all()[:4]
    testimonials = Testimonial.objects.filter(is_approved=True, featured=True)[:3]
    site_content = SiteContent.objects.order_by("-id").first()
    stats = {
        "courses": Course.objects.count(),
        "students": StudentProfile.objects.count(),
        "success_rate": 96,
        "materials": sum(course.materials.count() for course in Course.objects.all()),
    }
    return render(
        request,
        "main/home.html",
        {
            "courses": courses,
            "testimonials": testimonials,
            "stats": stats,
            "site_content": site_content,
            "announcements": Announcement.objects.filter(is_active=True)[:3],
        },
    )


def about(request):
    return render(
        request,
        "main/about.html",
        {
            "teachers": TeacherProfile.objects.filter(is_featured=True),
            "site_content": SiteContent.objects.order_by("-id").first(),
        },
    )


def course_list(request):
    courses = Course.objects.prefetch_related("batches__teacher__user")
    return render(request, "main/courses.html", {"courses": courses})


def admission(request):
    if request.method == "POST":
        form = AdmissionApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Application submitted successfully. We will contact you soon.")
            return redirect("admission")
    else:
        form = AdmissionApplicationForm()
    return render(request, "main/admission.html", {"form": form})


def contact(request):
    return render(request, "main/contact.html")


def gallery(request):
    gallery_items = GalleryItem.objects.filter(is_published=True)
    return render(request, "main/gallery.html", {"gallery_items": gallery_items})


def testimonials(request):
    existing_submission = None
    if request.user.is_authenticated and hasattr(request.user, "student_profile"):
        existing_submission = Testimonial.objects.filter(
            Q(submitted_by=request.user.student_profile) | Q(email__iexact=request.user.email)
        ).order_by("-submitted_at").first()

    if request.method == "POST":
        if not request.user.is_authenticated or not hasattr(request.user, "student_profile"):
            messages.error(request, "Only logged-in students can submit testimonials.")
            return redirect("login")
        if existing_submission:
            messages.warning(request, "You have already submitted a testimonial.")
            return redirect("testimonials")

        form = TestimonialSubmissionForm(request.POST, request.FILES)
        if form.is_valid():
            profile = request.user.student_profile
            testimonial = form.save(commit=False)
            testimonial.submitted_by = profile
            testimonial.student_name = str(profile)
            testimonial.email = form.cleaned_data["email"]
            testimonial.is_approved = False
            testimonial.featured = False
            testimonial.save()
            messages.success(request, "Your testimonial has been submitted for admin review.")
            return redirect("testimonials")
    else:
        form = TestimonialSubmissionForm()

    testimonials_qs = Testimonial.objects.filter(is_approved=True, featured=True)
    return render(
        request,
        "main/testimonials.html",
        {
            "testimonials": testimonials_qs,
            "form": form,
            "existing_submission": existing_submission,
        },
    )


def faq(request):
    faqs = [
        ("How do I apply?", "Use the admission form, then wait for admin approval."),
        ("When are classes held?", "Morning and evening batches are available."),
        ("Can I download notes?", "Yes. Approved students can download uploaded materials from the dashboard."),
    ]
    return render(request, "main/faq.html", {"faqs": faqs})


@admin_required
def staff_dashboard(request):
    attendance_summary = (
        AttendanceRecord.objects.values("status").annotate(total=Count("id")).order_by("status")
    )
    fee_summary = FeeRecord.objects.values("status").annotate(total=Count("id")).order_by("status")
    context = {
        "students_count": StudentProfile.objects.count(),
        "teachers_count": TeacherProfile.objects.count(),
        "courses_count": Course.objects.count(),
        "batches_count": Batch.objects.count(),
        "pending_admissions": AdmissionApplication.objects.filter(status="Pending").count(),
        "attendance_summary": attendance_summary,
        "fee_summary": fee_summary,
        "announcements": Announcement.objects.filter(is_active=True)[:5],
    }
    return render(request, "main/staff_dashboard.html", context)


@admin_required
def manage_students(request):
    query = request.GET.get("q", "").strip()
    if request.method == "POST":
        form = StudentCreateForm(request.POST)
        if form.is_valid():
            student = form.save()
            messages.success(request, f"Student account created for {student}.")
            return redirect("manage_students")
    else:
        form = StudentCreateForm()
    students = StudentProfile.objects.select_related("user", "assigned_batch")
    if query:
        students = students.filter(
            Q(user__username__icontains=query)
            | Q(user__first_name__icontains=query)
            | Q(user__last_name__icontains=query)
            | Q(user__email__icontains=query)
            | Q(phone__icontains=query)
            | Q(assigned_batch__name__icontains=query)
        )
    return render(request, "main/manage_students.html", {"form": form, "students": students, "query": query})


@admin_required
def manage_admissions(request):
    query = request.GET.get("q", "").strip()
    if request.method == "POST":
        application = AdmissionApplication.objects.get(pk=request.POST.get("application_id"))
        previous_status = application.status
        form = AdmissionStatusForm(request.POST, instance=application)
        if form.is_valid():
            application = form.save()
            if (
                application.applicant_role == "student"
                and application.status == "Approved"
                and previous_status != "Approved"
            ):
                try:
                    send_mail(
                        subject="Your Rasulpur Institute admission has been approved",
                        message=(
                            f"Hello {application.name},\n\n"
                            "Your student admission application has been approved by the admin.\n"
                            f"Course: {application.course or 'Not assigned yet'}\n\n"
                            "Please contact Rasulpur Institute for the next steps.\n\n"
                            "Regards,\n"
                            "Rasulpur Institute Admin"
                        ),
                        from_email=None,
                        recipient_list=[application.email],
                        fail_silently=False,
                    )
                    messages.success(request, f"Approval email sent to {application.email}.")
                except Exception:
                    messages.warning(
                        request,
                        f"Application approved for {application.name}, but the email could not be sent. Check mail settings.",
                    )
            messages.success(request, f"Application status updated for {application.name}.")
            return redirect("manage_admissions")

    applications = AdmissionApplication.objects.select_related("course")
    if query:
        applications = applications.filter(
            Q(name__icontains=query)
            | Q(email__icontains=query)
            | Q(phone__icontains=query)
            | Q(course__name__icontains=query)
            | Q(applicant_role__icontains=query)
            | Q(status__icontains=query)
        )
    return render(
        request,
        "main/manage_admissions.html",
        {"applications": applications, "status_choices": AdmissionApplication.STATUS_CHOICES, "query": query},
    )


@admin_required
def manage_gallery(request):
    if request.method == "POST":
        form = GalleryItemForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Gallery photo uploaded successfully.")
            return redirect("manage_gallery")
    else:
        form = GalleryItemForm()

    gallery_items = GalleryItem.objects.all()
    return render(
        request,
        "main/manage_gallery.html",
        {"form": form, "gallery_items": gallery_items, "editing_item": None, "edit_form": None},
    )


@admin_required
def edit_gallery_item(request, item_id):
    item = get_object_or_404(GalleryItem, pk=item_id)
    if request.method == "POST":
        form = GalleryItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, f"Gallery photo updated: {item.title}.")
            return redirect("manage_gallery")
    else:
        form = GalleryItemForm(instance=item)

    gallery_items = GalleryItem.objects.all()
    return render(
        request,
        "main/manage_gallery.html",
        {"form": GalleryItemForm(), "gallery_items": gallery_items, "editing_item": item, "edit_form": form},
    )


@admin_required
def delete_gallery_item(request, item_id):
    if request.method == "POST":
        item = get_object_or_404(GalleryItem, pk=item_id)
        title = item.title
        item.delete()
        messages.success(request, f"Gallery photo removed: {title}.")
    return redirect("manage_gallery")


@admin_required
def delete_application(request, application_id):
    if request.method == "POST":
        application = get_object_or_404(AdmissionApplication, pk=application_id)
        applicant_name = application.name
        application.delete()
        messages.success(request, f"Application removed for {applicant_name}.")
    return redirect("manage_admissions")


@admin_required
def registered_users(request):
    query = request.GET.get("q", "").strip()
    users = User.objects.order_by("-date_joined")
    if query:
        users = users.filter(
            Q(username__icontains=query)
            | Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
            | Q(email__icontains=query)
        )
    user_rows = []
    for user in users:
        if user.is_superuser or (user.is_staff and not hasattr(user, "teacher_profile")):
            role = "Admin"
        elif hasattr(user, "teacher_profile"):
            role = "Teacher"
        elif hasattr(user, "student_profile"):
            role = "Student"
        else:
            role = "User"
        user_rows.append({"user": user, "role": role})
    return render(request, "main/registered_users.html", {"user_rows": user_rows, "query": query})

# Create your views here.
