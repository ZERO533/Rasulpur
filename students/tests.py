from django.contrib.auth.models import User
from django.test import TestCase

from courses.models import Course
from students.models import StudentProfile, StudentResult


class StudentResultModelTests(TestCase):
    def test_save_populates_student_name(self):
        course = Course.objects.create(
            name="Mathematics",
            slug="mathematics",
            duration="3 months",
            fees="1200.00",
            level="Beginner",
            batch="Morning",
        )
        user = User.objects.create_user(
            username="rahim",
            first_name="Rahim",
            last_name="Uddin",
            password="testpass123",
        )
        profile = StudentProfile.objects.get(user=user)
        profile.enrolled_courses.add(course)

        result = StudentResult.objects.create(
            student=profile,
            exam_name="Midterm",
            subject="Algebra",
            marks_obtained="85.00",
            total_marks="100.00",
        )

        self.assertEqual(result.student_name, "Rahim Uddin")
