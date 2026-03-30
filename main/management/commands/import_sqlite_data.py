import sqlite3
from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.dateparse import parse_date, parse_datetime, parse_time
from django.utils.timezone import is_naive, make_aware

from attendance.models import AttendanceRecord
from courses.models import ClassSchedule, Course, StudyMaterial
from fees.models import FeeRecord
from main.models import AdmissionApplication, Announcement, Testimonial
from students.models import StudentProfile
from teachers.models import TeacherProfile


class Command(BaseCommand):
    help = "Import existing data from the old SQLite database into the current MySQL database."

    def add_arguments(self, parser):
        parser.add_argument(
            "--sqlite-path",
            required=True,
            help="Path to the source legacy SQLite database file.",
        )

    def handle(self, *args, **options):
        sqlite_path = Path(options["sqlite_path"])
        if not sqlite_path.exists():
            raise CommandError(f"SQLite database not found: {sqlite_path}")

        connection = sqlite3.connect(sqlite_path)
        connection.row_factory = sqlite3.Row
        sqlite_tables = {
            row["name"]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }

        user_map = {}
        course_map = {}

        def normalize_datetime(value):
            if not value:
                return None
            parsed = parse_datetime(value)
            if parsed and is_naive(parsed):
                return make_aware(parsed)
            return parsed

        with transaction.atomic():
            if "auth_user" in sqlite_tables:
                for row in connection.execute("SELECT * FROM auth_user").fetchall():
                    user, _ = User.objects.get_or_create(username=row["username"])
                    user.password = row["password"]
                    user.last_login = normalize_datetime(row["last_login"])
                    user.is_superuser = bool(row["is_superuser"])
                    user.first_name = row["first_name"]
                    user.last_name = row["last_name"]
                    user.email = row["email"]
                    user.is_staff = bool(row["is_staff"])
                    user.is_active = bool(row["is_active"])
                    user.date_joined = normalize_datetime(row["date_joined"]) or user.date_joined
                    user.save()
                    user_map[row["id"]] = user

            if "courses_course" in sqlite_tables:
                for row in connection.execute("SELECT * FROM courses_course").fetchall():
                    course, _ = Course.objects.get_or_create(
                        slug=row["slug"],
                        defaults={
                            "name": row["name"],
                            "duration": row["duration"],
                            "fees": row["fees"],
                            "level": row["level"],
                            "batch": row["batch"],
                            "description": row["description"],
                        },
                    )
                    course_map[row["id"]] = course

            if "courses_classschedule" in sqlite_tables:
                for row in connection.execute("SELECT * FROM courses_classschedule").fetchall():
                    course = course_map.get(row["course_id"])
                    if not course:
                        continue
                    ClassSchedule.objects.get_or_create(
                        course=course,
                        title=row["title"],
                        day=row["day"],
                        start_time=parse_time(row["start_time"]),
                        end_time=parse_time(row["end_time"]),
                        defaults={"room": row["room"]},
                    )

            if "courses_studymaterial" in sqlite_tables:
                for row in connection.execute("SELECT * FROM courses_studymaterial").fetchall():
                    course = course_map.get(row["course_id"])
                    if not course:
                        continue
                    StudyMaterial.objects.get_or_create(
                        course=course,
                        title=row["title"],
                        defaults={
                            "description": row["description"],
                            "file": row["file"],
                            "uploaded_at": normalize_datetime(row["uploaded_at"]),
                        },
                    )

            if "main_announcement" in sqlite_tables:
                for row in connection.execute("SELECT * FROM main_announcement").fetchall():
                    Announcement.objects.get_or_create(
                        title=row["title"],
                        defaults={
                            "body": row["body"],
                            "created_at": normalize_datetime(row["created_at"]),
                            "is_active": bool(row["is_active"]),
                        },
                    )

            if "main_testimonial" in sqlite_tables:
                for row in connection.execute("SELECT * FROM main_testimonial").fetchall():
                    Testimonial.objects.get_or_create(
                        student_name=row["student_name"],
                        course_name=row["course_name"],
                        defaults={
                            "quote": row["quote"],
                            "result": row["result"],
                            "featured": bool(row["featured"]),
                        },
                    )

            if "main_admissionapplication" in sqlite_tables:
                for row in connection.execute("SELECT * FROM main_admissionapplication").fetchall():
                    AdmissionApplication.objects.get_or_create(
                        email=row["email"],
                        phone=row["phone"],
                        defaults={
                            "name": row["name"],
                            "course": course_map.get(row["course_id"]),
                            "message": row["message"],
                            "status": row["status"],
                            "created_at": normalize_datetime(row["created_at"]),
                        },
                    )

            profile_map = {}
            if "students_studentprofile" in sqlite_tables:
                for row in connection.execute("SELECT * FROM students_studentprofile").fetchall():
                    user = user_map.get(row["user_id"])
                    if not user:
                        continue
                    profile, _ = StudentProfile.objects.get_or_create(user=user)
                    profile.phone = row["phone"]
                    profile.batch = row["batch"]
                    profile.admission_date = parse_date(row["admission_date"]) if row["admission_date"] else profile.admission_date
                    profile.fees_status = row["fees_status"]
                    profile.approved = bool(row["approved"])
                    profile.save()
                    profile_map[row["id"]] = profile

            if "students_studentprofile_enrolled_courses" in sqlite_tables:
                for row in connection.execute("SELECT * FROM students_studentprofile_enrolled_courses").fetchall():
                    profile = profile_map.get(row["studentprofile_id"])
                    course = course_map.get(row["course_id"])
                    if profile and course:
                        profile.enrolled_courses.add(course)

            if "attendance_attendancerecord" in sqlite_tables:
                for row in connection.execute("SELECT * FROM attendance_attendancerecord").fetchall():
                    profile = profile_map.get(row["student_id"])
                    if not profile:
                        continue
                    AttendanceRecord.objects.get_or_create(
                        student=profile,
                        date=parse_date(row["date"]),
                        defaults={"status": row["status"], "note": row["note"]},
                    )

            if "fees_feerecord" in sqlite_tables:
                for row in connection.execute("SELECT * FROM fees_feerecord").fetchall():
                    profile = profile_map.get(row["student_id"])
                    if not profile:
                        continue
                    FeeRecord.objects.get_or_create(
                        student=profile,
                        amount=row["amount"],
                        due_date=parse_date(row["due_date"]),
                        defaults={
                            "status": row["status"],
                            "paid_on": parse_date(row["paid_on"]) if row["paid_on"] else None,
                            "remarks": row["remarks"],
                        },
                    )

            if "teachers_teacherprofile" in sqlite_tables:
                for row in connection.execute("SELECT * FROM teachers_teacherprofile").fetchall():
                    user = user_map.get(row["user_id"])
                    if not user:
                        continue
                    TeacherProfile.objects.get_or_create(
                        user=user,
                        defaults={
                            "specialization": row["specialization"],
                            "phone": row["phone"],
                            "bio": row["bio"],
                            "joined_on": parse_date(row["joined_on"]) if row["joined_on"] else None,
                            "is_featured": bool(row["is_featured"]),
                        },
                    )

        connection.close()
        self.stdout.write(self.style.SUCCESS(f"Imported available data from {sqlite_path}"))
