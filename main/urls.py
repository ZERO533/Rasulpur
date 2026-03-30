from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("courses/", views.course_list, name="course_list"),
    path("admission/", views.admission, name="admission"),
    path("contact/", views.contact, name="contact"),
    path("gallery/", views.gallery, name="gallery"),
    path("testimonials/", views.testimonials, name="testimonials"),
    path("faq/", views.faq, name="faq"),
    path("staff-dashboard/", views.staff_dashboard, name="staff_dashboard"),
    path("manage-students/", views.manage_students, name="manage_students"),
    path("manage-admissions/", views.manage_admissions, name="manage_admissions"),
    path("manage-admissions/<int:application_id>/delete/", views.delete_application, name="delete_application"),
    path("manage-gallery/", views.manage_gallery, name="manage_gallery"),
    path("manage-gallery/<int:item_id>/edit/", views.edit_gallery_item, name="edit_gallery_item"),
    path("manage-gallery/<int:item_id>/delete/", views.delete_gallery_item, name="delete_gallery_item"),
    path("registered-users/", views.registered_users, name="registered_users"),
]
