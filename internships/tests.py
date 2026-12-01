from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from .models import InternshipRequest

User = get_user_model()


def make_user(username, role):
    user = User.objects.create_user(username=username, password="pass12345!")
    user.groups.add(Group.objects.get_or_create(name=role)[0])
    return user


class InternshipFlowTests(TestCase):
    def setUp(self):
        self.s1 = make_user("s1", "Student")
        self.s2 = make_user("s2", "Student")
        self.lec = make_user("lec", "Lecturer")
        self.req = InternshipRequest.objects.create(student=self.s1, company_name="Acme", position="Dev")

    def login(self, username):
        self.client.login(username=username, password="pass12345!")

    def test_student_creates_request(self):
        self.login("s1")
        resp = self.client.post(reverse("request_create"), {"company_name": "X", "position": "Y", "duration_weeks": 12})
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(InternshipRequest.objects.filter(student=self.s1).count(), 2)

    def test_student_cannot_view_others_request(self):
        self.login("s2")
        self.assertEqual(self.client.get(self.req.get_absolute_url()).status_code, 403)

    def test_lecturer_can_approve(self):
        self.login("lec")
        self.client.post(reverse("request_review", args=[self.req.pk]), {"decision": "approved", "comment": "Good"})
        self.req.refresh_from_db()
        self.assertEqual(self.req.status, "approved")
        self.assertEqual(self.req.reviewed_by, self.lec)

    def test_student_cannot_approve(self):
        self.login("s1")
        resp = self.client.post(reverse("request_review", args=[self.req.pk]), {"decision": "approved"})
        self.assertEqual(resp.status_code, 403)
        self.req.refresh_from_db()
        self.assertEqual(self.req.status, "pending")
