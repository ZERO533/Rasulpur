from django.db import migrations, models


def populate_attendance_student_names(apps, schema_editor):
    AttendanceRecord = apps.get_model("attendance", "AttendanceRecord")
    for record in AttendanceRecord.objects.select_related("student__user"):
        user = record.student.user
        full_name = f"{user.first_name} {user.last_name}".strip()
        record.student_name = full_name or user.username
        record.save(update_fields=["student_name"])


class Migration(migrations.Migration):

    dependencies = [
        ("attendance", "0001_initial"),
        ("students", "0003_studentresult"),
    ]

    operations = [
        migrations.AddField(
            model_name="attendancerecord",
            name="student_name",
            field=models.CharField(db_index=True, default="", editable=False, max_length=150),
            preserve_default=False,
        ),
        migrations.AlterModelOptions(
            name="attendancerecord",
            options={"ordering": ["-date", "student_name"]},
        ),
        migrations.RunPython(populate_attendance_student_names, migrations.RunPython.noop),
    ]
