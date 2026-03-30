from django.db import migrations, models


def populate_student_result_names(apps, schema_editor):
    StudentResult = apps.get_model("students", "StudentResult")
    for result in StudentResult.objects.select_related("student__user"):
        user = result.student.user
        full_name = f"{user.first_name} {user.last_name}".strip()
        result.student_name = full_name or user.username
        result.save(update_fields=["student_name"])


class Migration(migrations.Migration):

    dependencies = [
        ("students", "0003_studentresult"),
    ]

    operations = [
        migrations.AddField(
            model_name="studentresult",
            name="student_name",
            field=models.CharField(db_index=True, default="", editable=False, max_length=150),
            preserve_default=False,
        ),
        migrations.AlterModelOptions(
            name="studentresult",
            options={"ordering": ["-published_at", "student_name", "exam_name", "subject"]},
        ),
        migrations.RunPython(populate_student_result_names, migrations.RunPython.noop),
    ]
