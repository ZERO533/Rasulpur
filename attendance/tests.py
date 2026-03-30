from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase

from attendance.models import AttendanceRecord
from courses.models import Course
from students.models import StudentProfile


class AttendanceRecordModelTests(TestCase):
    def test_save_populates_student_name(self):
        course = Course.objects.create(
            name="Science",
            slug="science",
            duration="3 months",
            fees="1000.00",
            level="Beginner",
            batch="Morning",
        )
        user = User.objects.create_user(
            username="karim",
            first_name="Karim",
            last_name="Ali",
            password="testpass123",
        )
        profile = StudentProfile.objects.get(user=user)
        profile.enrolled_courses.add(course)

        record = AttendanceRecord.objects.create(
            student=profile,
            date=date(2026, 3, 28),
            status="Present",
        )

        self.assertEqual(record.student_name, "Karim Ali")
