from django.contrib.auth.models import Group, User
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import TeacherProfile


@receiver(post_save, sender=TeacherProfile)
def assign_teacher_group(sender, instance, created, **kwargs):
    teachers_group, _ = Group.objects.get_or_create(name="Teachers")
    instance.user.groups.add(teachers_group)
    if not instance.user.is_staff:
        instance.user.is_staff = True
        instance.user.save(update_fields=["is_staff"])
