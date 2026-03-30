from django.urls import path

from . import views

urlpatterns = [
    path("", views.teacher_list, name="teacher_list"),
    path("dashboard/", views.teacher_dashboard, name="teacher_dashboard"),
    path("profile/", views.teacher_profile, name="teacher_profile"),
    path("materials/upload/", views.upload_material, name="teacher_upload_material"),
    path("manage/", views.manage_teachers, name="manage_teachers"),
    path("manage/<int:teacher_id>/edit/", views.edit_teacher, name="edit_teacher"),
    path("manage/<int:teacher_id>/delete/", views.delete_teacher, name="delete_teacher"),
]
