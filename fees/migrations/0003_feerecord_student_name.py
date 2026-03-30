from django.db import migrations, models


def populate_fee_student_names(apps, schema_editor):
    FeeRecord = apps.get_model("fees", "FeeRecord")
    for record in FeeRecord.objects.select_related("student__user"):
        user = record.student.user
        full_name = f"{user.first_name} {user.last_name}".strip()
        record.student_name = full_name or user.username
        record.save(update_fields=["student_name"])


class Migration(migrations.Migration):

    dependencies = [
        ("fees", "0002_feerecord_receipt_file_feerecord_receipt_number"),
        ("students", "0003_studentresult"),
    ]

    operations = [
        migrations.AddField(
            model_name="feerecord",
            name="student_name",
            field=models.CharField(db_index=True, default="", editable=False, max_length=150),
            preserve_default=False,
        ),
        migrations.AlterModelOptions(
            name="feerecord",
            options={"ordering": ["due_date", "student_name"]},
        ),
        migrations.RunPython(populate_fee_student_names, migrations.RunPython.noop),
    ]
