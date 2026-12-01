from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


def make_user(username, role="Student", **kw):
    user = User.objects.create_user(username=username, password="pass12345!", **kw)
    user.groups.add(Group.objects.get_or_create(name=role)[0])
    return user


class AccessControlTests(TestCase):
    def test_profile_requires_login(self):
        resp = self.client.get(reverse("profile"))
        self.assertRedirects(resp, f"{reverse('login')}?next={reverse('profile')}")

    def test_student_gets_403_on_lecturer_dashboard(self):
        make_user("stu")
        self.client.login(username="stu", password="pass12345!")
        self.assertEqual(self.client.get(reverse("lecturer_dashboard")).status_code, 403)

    def test_lecturer_can_open_lecturer_dashboard(self):
        make_user("lec", "Lecturer")
        self.client.login(username="lec", password="pass12345!")
        self.assertEqual(self.client.get(reverse("lecturer_dashboard")).status_code, 200)

    def test_only_admin_can_manage_users(self):
        make_user("lec", "Lecturer")
        self.client.login(username="lec", password="pass12345!")
        self.assertEqual(self.client.get(reverse("manage_users")).status_code, 403)


class RegistrationTests(TestCase):
    def test_register_creates_student_and_logs_in(self):
        data = {
            "username": "newbie", "first_name": "New", "last_name": "Student", "email": "new@campus.example",
            "student_id": "6500000001", "faculty": "Science",
            "password1": "S0me-Strong-Pass!", "password2": "S0me-Strong-Pass!",
        }
        resp = self.client.post(reverse("register"), data)
        self.assertRedirects(resp, reverse("dashboard"))
        user = User.objects.get(username="newbie")
        self.assertEqual(user.role, "Student")
        self.assertEqual(user.student_id, "6500000001")
