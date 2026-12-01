from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.functional import cached_property


class CustomUser(AbstractUser):
    """User with campus-specific fields. Role is derived from Django Groups."""

    STUDENT, LECTURER, ADMIN = "Student", "Lecturer", "Admin"

    student_id = models.CharField(max_length=10, blank=True, null=True)
    faculty = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"{self.username} ({self.get_full_name() or 'User'})"

    @cached_property
    def role(self):
        """Highest role wins: Admin > Lecturer > Student."""
        if self.is_superuser:
            return self.ADMIN
        names = set(self.groups.values_list("name", flat=True))
        if self.ADMIN in names:
            return self.ADMIN
        if self.LECTURER in names:
            return self.LECTURER
        return self.STUDENT

    @property
    def is_admin_role(self):
        return self.role == self.ADMIN

    @property
    def is_lecturer_role(self):
        return self.role == self.LECTURER

    @property
    def is_student_role(self):
        return self.role == self.STUDENT

    @property
    def display_name(self):
        return self.get_full_name() or self.username

    @property
    def initials(self):
        parts = (self.get_full_name() or self.username).split()
        return "".join(p[0] for p in parts[:2]).upper()
