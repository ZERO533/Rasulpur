from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase

from courses.models import Course
from fees.models import FeeRecord
from students.models import StudentProfile


class FeeRecordModelTests(TestCase):
    def test_save_populates_student_name(self):
        course = Course.objects.create(
            name="English",
            slug="english",
            duration="2 months",
            fees="900.00",
            level="Beginner",
            batch="Evening",
        )
        user = User.objects.create_user(
            username="salma",
            first_name="Salma",
            last_name="Begum",
            password="testpass123",
        )
        profile = StudentProfile.objects.get(user=user)
        profile.enrolled_courses.add(course)

        record = FeeRecord.objects.create(
            student=profile,
            amount="500.00",
            due_date=date(2026, 4, 1),
        )

        self.assertEqual(record.student_name, "Salma Begum")
