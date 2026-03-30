from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import StudentProfile


@receiver(post_save, sender=User)
def create_student_profile(sender, instance, created, **kwargs):
    if created and not instance.is_staff and not instance.is_superuser and not hasattr(instance, "student_profile"):
        StudentProfile.objects.create(user=instance, phone="")
