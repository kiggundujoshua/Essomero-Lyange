from django.contrib.auth.models import User
from django.db import models


class Staff(models.Model):
    ROLES = [
        ("ADMIN", "Administrator"),
        ("HEAD", "Headteacher"),
        ("DIRECTOR", "Director"),
        ("DOS", "Director of Studies"),
        ("BURSAR", "Bursar"),
        ("TEACHER", "Class Teacher"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLES)
    phone = models.CharField(max_length=30, blank=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class AcademicYear(models.Model):
    name = models.CharField(max_length=20)
    start_date = models.DateField()
    end_date = models.DateField()
    active = models.BooleanField(default=False)

    def __str__(self):
        return self.name


class Term(models.Model):
    academic_year = models.ForeignKey(
        AcademicYear, on_delete=models.CASCADE, related_name="terms"
    )
    name = models.CharField(max_length=30)
    start_date = models.DateField()
    end_date = models.DateField()

    def __str__(self):
        return f"{self.academic_year} - {self.name}"


class SchoolClass(models.Model):
    name = models.CharField(max_length=50)
    teacher = models.ForeignKey(
        Staff,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="classes",
    )

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "school classes"

    def __str__(self):
        return self.name


class Learner(models.Model):
    GENDER = [("M", "Male"), ("F", "Female")]

    admission_number = models.CharField(max_length=30, unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    gender = models.CharField(max_length=1, choices=GENDER)
    date_of_birth = models.DateField(null=True, blank=True)
    photo = models.ImageField(upload_to="learners/", blank=True, null=True)
    active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.admission_number} - {self.first_name} {self.last_name}"


class Guardian(models.Model):
    user = models.OneToOneField(
        User, null=True, blank=True, on_delete=models.SET_NULL
    )
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=30)
    email = models.EmailField(blank=True)
    learners = models.ManyToManyField(Learner, related_name="guardians")

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Enrollment(models.Model):
    learner = models.ForeignKey(
        Learner, on_delete=models.CASCADE, related_name="enrollments"
    )
    school_class = models.ForeignKey(SchoolClass, on_delete=models.PROTECT)
    term = models.ForeignKey(Term, on_delete=models.PROTECT)

    class Meta:
        unique_together = ("learner", "school_class", "term")


class Attendance(models.Model):
    STATUS = [
        ("P", "Present"),
        ("A", "Absent"),
        ("L", "Late"),
    ]

    learner = models.ForeignKey(
        Learner, on_delete=models.CASCADE, related_name="attendance"
    )
    school_class = models.ForeignKey(SchoolClass, on_delete=models.PROTECT)
    date = models.DateField()
    status = models.CharField(max_length=1, choices=STATUS)
    recorded_by = models.ForeignKey(Staff, on_delete=models.PROTECT)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("learner", "school_class", "date")


class Subject(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return self.name


class Assessment(models.Model):
    TYPES = [
        ("WORK", "Class work"),
        ("TEST", "Test"),
        ("EXAM", "Examination"),
    ]

    term = models.ForeignKey(Term, on_delete=models.CASCADE)
    school_class = models.ForeignKey(SchoolClass, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    assessment_type = models.CharField(max_length=20, choices=TYPES)
    maximum_score = models.DecimalField(
        max_digits=6, decimal_places=2, default=100
    )


class Mark(models.Model):
    assessment = models.ForeignKey(
        Assessment, on_delete=models.CASCADE, related_name="marks"
    )
    learner = models.ForeignKey(Learner, on_delete=models.CASCADE)
    score = models.DecimalField(max_digits=6, decimal_places=2)
    comment = models.CharField(max_length=300, blank=True)

    class Meta:
        unique_together = ("assessment", "learner")


class FeeItem(models.Model):
    name = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return self.name


class FeeCharge(models.Model):
    learner = models.ForeignKey(
        Learner, on_delete=models.CASCADE, related_name="charges"
    )
    fee_item = models.ForeignKey(FeeItem, on_delete=models.PROTECT)
    term = models.ForeignKey(Term, on_delete=models.PROTECT)
    amount = models.DecimalField(max_digits=12, decimal_places=2)


class Payment(models.Model):
    METHODS = [
        ("CASH", "Cash"),
        ("BANK", "Bank"),
        ("MOBILE_MONEY", "Mobile Money"),
    ]

    learner = models.ForeignKey(
        Learner, on_delete=models.PROTECT, related_name="payments"
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    method = models.CharField(max_length=20, choices=METHODS)
    received_by = models.ForeignKey(Staff, on_delete=models.PROTECT)
    reference = models.CharField(max_length=100, blank=True)
    received_at = models.DateTimeField(auto_now_add=True)
    receipt_number = models.CharField(max_length=40, unique=True)


class Announcement(models.Model):
    AUDIENCES = [
        ("ALL", "Everyone"),
        ("STAFF", "Staff"),
        ("GUARDIAN", "Guardians"),
        ("LEARNER", "Learners"),
    ]

    title = models.CharField(max_length=200)
    message = models.TextField()
    audience = models.CharField(max_length=20, choices=AUDIENCES, default="ALL")
    send_sms = models.BooleanField(default=False)
    created_by = models.ForeignKey(Staff, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
