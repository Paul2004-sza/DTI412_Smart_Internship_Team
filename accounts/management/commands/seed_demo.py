from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand
from django.utils import timezone

from internships.models import InternshipRequest

PASSWORD = "Demo@12345"


class Command(BaseCommand):
    help = "Create demo users (Student / Lecturer / Admin) and sample internship requests."

    def handle(self, *args, **options):
        User = get_user_model()
        groups = {n: Group.objects.get_or_create(name=n)[0] for n in ("Student", "Lecturer", "Admin")}

        def make(username, first, last, role, **extra):
            user, created = User.objects.get_or_create(
                username=username,
                defaults={"first_name": first, "last_name": last, "email": f"{username}@campus.example", **extra},
            )
            if created:
                user.set_password(PASSWORD)
                user.is_staff = role == "Admin"
                user.save()
            user.groups.set([groups[role]])
            return user

        make("demo_admin", "Anan", "Admin", "Admin", faculty="Information Technology")
        lecturer = make("demo_lecturer", "Lalita", "Reviewer", "Lecturer", faculty="Information Technology")
        s1 = make("demo_student1", "Somchai", "Jaidee", "Student", student_id="6501234567", faculty="Information Technology")
        s2 = make("demo_student2", "Malee", "Suksan", "Student", student_id="6507654321", faculty="Engineering")

        if not InternshipRequest.objects.exists():
            InternshipRequest.objects.create(student=s1, company_name="Siam Cloud Co.", position="Backend Developer Intern",
                                             description="Build REST APIs with Django.", duration_weeks=16)
            InternshipRequest.objects.create(student=s1, company_name="Bangkok Data Labs", position="Data Analyst Intern",
                                             description="Dashboards and reporting.", duration_weeks=12,
                                             status="approved", reviewed_by=lecturer, reviewed_at=timezone.now(),
                                             reviewer_comment="Great fit for your major. Approved.")
            InternshipRequest.objects.create(student=s2, company_name="Thai Robotics", position="Embedded Systems Intern",
                                             description="Firmware testing.", duration_weeks=20)
            InternshipRequest.objects.create(student=s2, company_name="QuickMart Delivery", position="Operations Intern",
                                             duration_weeks=8, status="rejected", reviewed_by=lecturer,
                                             reviewed_at=timezone.now(),
                                             reviewer_comment="Not related to your field of study. Please reapply elsewhere.")
        self.stdout.write(self.style.SUCCESS(
            f"Demo data ready. Users: demo_admin / demo_lecturer / demo_student1 / demo_student2  (password: {PASSWORD})"))
