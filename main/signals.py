from datetime import time
from decimal import Decimal

from django.db.models.signals import post_migrate
from django.dispatch import receiver
from django.utils.text import slugify
from django.contrib.auth.models import User

from courses.models import Batch, ClassSchedule, Course
from students.models import StudentProfile, StudentResult
from teachers.models import TeacherProfile

from .models import Announcement, Testimonial


@receiver(post_migrate)
def seed_initial_data(sender, **kwargs):
    if sender.name != "main":
        return

    course_data = [
        {
            "name": "Basic Computer",
            "duration": "3 Months",
            "fees": Decimal("4500.00"),
            "level": "Beginner",
            "batch": "Morning",
            "description": "Computer fundamentals, typing, MS Office, and internet usage.",
        },
        {
            "name": "Programming with Python",
            "duration": "4 Months",
            "fees": Decimal("7000.00"),
            "level": "Intermediate",
            "batch": "Evening",
            "description": "Python basics, problem solving, file handling, and mini projects.",
        },
        {
            "name": "Java Programming",
            "duration": "5 Months",
            "fees": Decimal("8000.00"),
            "level": "Intermediate",
            "batch": "Morning",
            "description": "Core Java, OOP, collections, and desktop application practice.",
        },
        {
            "name": "Web Development",
            "duration": "6 Months",
            "fees": Decimal("9500.00"),
            "level": "Advanced",
            "batch": "Evening",
            "description": "HTML, CSS, JavaScript, Django basics, and deployment workflow.",
        },
        {
            "name": "Tally",
            "duration": "2 Months",
            "fees": Decimal("5000.00"),
            "level": "Beginner",
            "batch": "Morning",
            "description": "Accounting workflows, GST entries, reporting, and inventory basics.",
        },
    ]

    for item in course_data:
        course, created = Course.objects.get_or_create(slug=slugify(item["name"]), defaults=item)
        if created:
            ClassSchedule.objects.create(
                course=course,
                title="Theory Session",
                day="Monday",
                start_time=time(8, 0) if course.batch == "Morning" else time(18, 0),
                end_time=time(9, 30) if course.batch == "Morning" else time(19, 30),
                room="Lab 1",
            )
            ClassSchedule.objects.create(
                course=course,
                title="Practical Lab",
                day="Wednesday",
                start_time=time(8, 0) if course.batch == "Morning" else time(18, 0),
                end_time=time(9, 30) if course.batch == "Morning" else time(19, 30),
                room="Lab 2",
            )

    Announcement.objects.get_or_create(
        title="New Batch Admission Open",
        defaults={
            "body": "Admissions are open for the new monthly batch. Apply online to reserve your seat.",
            "audience": "all",
            "category": "general",
        },
    )
    Announcement.objects.get_or_create(
        title="Exam Preparation Session",
        defaults={
            "body": "Extra doubt-clearing and revision sessions are available every Friday evening.",
            "audience": "students",
            "category": "exam",
        },
    )
    Announcement.objects.get_or_create(
        title="Summer Vacation Notice",
        defaults={
            "body": "The institute will remain closed from 10 June to 17 June for summer vacation.",
            "audience": "students",
            "category": "vacation",
        },
    )
    Testimonial.objects.get_or_create(
        student_name="Sadia Akter",
        defaults={
            "course_name": "Web Development",
            "quote": "The project-based training helped me build confidence and land my first freelance work.",
            "result": "Now working on client websites",
        },
    )
    Testimonial.objects.get_or_create(
        student_name="Imran Hossain",
        defaults={
            "course_name": "Programming with Python",
            "quote": "Clear explanations and regular assignments made programming much easier to learn.",
            "result": "Built multiple automation mini-projects",
        },
    )

    teacher_data = [
        {
            "username": "ayesha.rahman",
            "first_name": "Ayesha",
            "last_name": "Rahman",
            "email": "ayesha@rasulpurinstitute.com",
            "specialization": "Programming",
            "phone": "+91 90000 10001",
            "bio": "Teaches C, Python, and problem-solving fundamentals.",
        },
        {
            "username": "rafiul.karim",
            "first_name": "Rafiul",
            "last_name": "Karim",
            "email": "rafiul@rasulpurinstitute.com",
            "specialization": "Web Development",
            "phone": "+91 90000 10002",
            "bio": "Focuses on HTML, CSS, JavaScript, and full-stack web projects.",
        },
        {
            "username": "nusrat.jahan",
            "first_name": "Nusrat",
            "last_name": "Jahan",
            "email": "nusrat@rasulpurinstitute.com",
            "specialization": "Accounts and Tally",
            "phone": "+91 90000 10003",
            "bio": "Guides students in accounting software and practical ledger workflows.",
        },
    ]

    for item in teacher_data:
        user, _ = User.objects.get_or_create(
            username=item["username"],
            defaults={
                "first_name": item["first_name"],
                "last_name": item["last_name"],
                "email": item["email"],
                "is_staff": True,
            },
        )
        if not user.has_usable_password():
            user.set_password("Teacher@12345")
            user.save(update_fields=["password"])
        TeacherProfile.objects.get_or_create(
            user=user,
            defaults={
                "specialization": item["specialization"],
                "phone": item["phone"],
                "bio": item["bio"],
            },
        )

    teacher_map = {teacher.specialization: teacher for teacher in TeacherProfile.objects.select_related("user")}
    for course in Course.objects.all():
        teacher = None
        if "Python" in course.name or "Java" in course.name or "Computer" in course.name:
            teacher = teacher_map.get("Programming")
        elif "Web" in course.name:
            teacher = teacher_map.get("Web Development")
        elif "Tally" in course.name:
            teacher = teacher_map.get("Accounts and Tally")

        batch, _ = Batch.objects.get_or_create(
            course=course,
            name=f"{course.batch} Batch A",
            defaults={
                "teacher": teacher,
                "session": course.batch,
                "room": "Lab 1" if course.batch == "Morning" else "Lab 2",
                "status": "Running",
            },
        )
        course.schedules.filter(batch__isnull=True).update(batch=batch)

    for profile in StudentProfile.objects.filter(assigned_batch__isnull=True).prefetch_related("enrolled_courses"):
        enrolled_course = profile.enrolled_courses.filter(batch=profile.batch).first() or profile.enrolled_courses.first()
        if not enrolled_course:
            continue
        assigned_batch = enrolled_course.batches.filter(session=profile.batch).first() or enrolled_course.batches.first()
        if assigned_batch:
            profile.assigned_batch = assigned_batch
            profile.save(update_fields=["assigned_batch"])

    first_student = StudentProfile.objects.select_related("user").first()
    if first_student:
        StudentResult.objects.get_or_create(
            student=first_student,
            exam_name="Mid Term Assessment",
            subject="Programming Fundamentals",
            defaults={
                "marks_obtained": 84,
                "total_marks": 100,
                "grade": "A",
                "remarks": "Strong logical problem solving.",
            },
        )
