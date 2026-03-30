def role_flags(request):
    user = request.user
    is_teacher = False
    is_student = False
    if user.is_authenticated:
        is_teacher = hasattr(user, "teacher_profile") or user.groups.filter(name="Teachers").exists()
        is_student = hasattr(user, "student_profile")
    return {"is_teacher": is_teacher, "is_student": is_student}
