from django.db import models


class Course(models.Model):
    LEVEL_CHOICES = [
        ("Beginner", "Beginner"),
        ("Intermediate", "Intermediate"),
        ("Advanced", "Advanced"),
    ]

    BATCH_CHOICES = [
        ("Morning", "Morning"),
        ("Evening", "Evening"),
    ]

    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(unique=True)
    duration = models.CharField(max_length=100)
    fees = models.DecimalField(max_digits=10, decimal_places=2)
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES)
    batch = models.CharField(max_length=20, choices=BATCH_CHOICES, default="Morning")
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Batch(models.Model):
    STATUS_CHOICES = [
        ("Upcoming", "Upcoming"),
        ("Running", "Running"),
        ("Completed", "Completed"),
    ]

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="batches")
    teacher = models.ForeignKey(
        "teachers.TeacherProfile",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="batches",
    )
    name = models.CharField(max_length=120)
    session = models.CharField(max_length=20, choices=Course.BATCH_CHOICES, default="Morning")
    room = models.CharField(max_length=80, blank=True)
    start_date = models.DateField(null=True, blank=True)
    seats = models.PositiveIntegerField(default=25)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Upcoming")

    class Meta:
        ordering = ["course__name", "name"]
        unique_together = ("course", "name")

    def __str__(self):
        return f"{self.course.name} - {self.name}"


class ClassSchedule(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="schedules")
    batch = models.ForeignKey(Batch, on_delete=models.CASCADE, null=True, blank=True, related_name="schedules")
    title = models.CharField(max_length=120)
    day = models.CharField(max_length=20)
    start_time = models.TimeField()
    end_time = models.TimeField()
    room = models.CharField(max_length=80, blank=True)

    class Meta:
        ordering = ["course__name", "day", "start_time"]

    def __str__(self):
        return f"{self.course.name} - {self.title}"


class StudyMaterial(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="materials")
    batch = models.ForeignKey(Batch, on_delete=models.CASCADE, null=True, blank=True, related_name="materials")
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    file = models.FileField(upload_to="materials/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self):
        return self.title

# Create your models here.
