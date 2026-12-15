from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils.timezone import localdate
from rest_framework.test import APITestCase

from .models import Activity, Membership, Project, Ticket


User = get_user_model()


class TrackerApiTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username="admin", email="admin@example.com", password="StrongPass123!"
        )
        self.developer = User.objects.create_user(
            username="dev", email="dev@example.com", password="StrongPass123!"
        )
        self.outsider = User.objects.create_user(
            username="outsider", email="outside@example.com", password="StrongPass123!"
        )
        self.project = Project.objects.create(name="API", created_by=self.admin)
        Membership.objects.create(
            project=self.project, user=self.admin, role=Membership.Role.ADMIN
        )
        Membership.objects.create(
            project=self.project, user=self.developer, role=Membership.Role.DEVELOPER
        )

    def authenticate(self, user):
        self.client.force_authenticate(user=user)

    def test_registration_and_project_scoped_visibility(self):
        response = self.client.post(
            "/api/auth/register/",
            {"username": "new-user", "email": "new@example.com", "password": "StrongPass123!"},
        )
        self.assertEqual(response.status_code, 201)
        self.assertFalse(response.data.get("password"))
        duplicate = self.client.post(
            "/api/auth/register/",
            {"username": "another-user", "email": "NEW@example.com", "password": "StrongPass456!"},
        )
        self.assertEqual(duplicate.status_code, 400)

        self.authenticate(self.outsider)
        response = self.client.get("/api/projects/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["results"], [])
        self.assertEqual(
            self.client.get(f"/api/projects/{self.project.pk}/").status_code, 404
        )

    def test_developer_can_create_comment_and_move_ticket(self):
        backlog_tail = Ticket.objects.create(
            project=self.project,
            title="Another backlog issue",
            order=1,
            created_by=self.admin,
        )
        review_ticket = Ticket.objects.create(
            project=self.project,
            title="Existing review issue",
            status=Ticket.Status.CODE_REVIEW,
            created_by=self.admin,
        )
        self.authenticate(self.developer)
        response = self.client.post(
            "/api/tickets/",
            {
                "project": self.project.pk,
                "title": "Unexpected response",
                "description": "Repro steps",
                "priority": "high",
                "issue_type": "bug",
            },
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data["order"], 1)
        ticket_id = response.data["id"]
        self.assertTrue(
            Activity.objects.filter(
                ticket_id=ticket_id,
                actor=self.developer,
                field="created",
            ).exists()
        )
        response = self.client.patch(
            f"/api/tickets/{ticket_id}/",
            {"status": "code_review", "order": 0},
        )
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data["status"], "code_review")
        backlog_tail.refresh_from_db()
        review_ticket.refresh_from_db()
        self.assertEqual(backlog_tail.order, 0)
        self.assertEqual(response.data["order"], 0)
        self.assertEqual(review_ticket.order, 1)
        response = self.client.patch(
            f"/api/tickets/{backlog_tail.pk}/",
            {"status": "code_review"},
        )
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data["order"], 2)
        self.assertTrue(
            Activity.objects.filter(
                ticket_id=ticket_id,
                actor=self.developer,
                field="status",
                old_value="Backlog",
                new_value="Code Review",
            ).exists()
        )

        response = self.client.post(
            "/api/comments/", {"ticket": ticket_id, "body": "Fix is ready for review."}
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data["author"]["username"], "dev")

    def test_assignee_must_be_a_project_member(self):
        self.authenticate(self.developer)
        response = self.client.post(
            "/api/tickets/",
            {
                "project": self.project.pk,
                "title": "Outsider assignment",
                "assignee_id": self.outsider.pk,
            },
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("assignee_id", response.data)

    def test_only_project_admin_can_delete_tickets_or_add_members(self):
        ticket = Ticket.objects.create(
            project=self.project,
            title="Protected",
            created_by=self.admin,
        )
        self.authenticate(self.developer)
        self.assertEqual(self.client.delete(f"/api/tickets/{ticket.pk}/").status_code, 403)
        response = self.client.post(
            f"/api/projects/{self.project.pk}/members/",
            {"email": self.outsider.email, "role": "developer"},
        )
        self.assertEqual(response.status_code, 403)

        self.authenticate(self.admin)
        response = self.client.post(
            f"/api/projects/{self.project.pk}/members/",
            {"email": self.outsider.email, "role": "developer"},
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertTrue(
            Membership.objects.filter(project=self.project, user=self.outsider).exists()
        )
        self.assertEqual(self.client.delete(f"/api/tickets/{ticket.pk}/").status_code, 204)

    def test_analytics_and_ticket_filters_are_project_scoped(self):
        Ticket.objects.create(
            project=self.project,
            title="Open critical bug",
            priority=Ticket.Priority.CRITICAL,
            issue_type=Ticket.Type.BUG,
            due_date=localdate() - timedelta(days=1),
            created_by=self.admin,
        )
        Ticket.objects.create(
            project=self.project,
            title="Resolved bug",
            status=Ticket.Status.DONE,
            issue_type=Ticket.Type.BUG,
            created_by=self.admin,
        )
        self.authenticate(self.developer)
        response = self.client.get(f"/api/projects/{self.project.pk}/analytics/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["open_bugs"], 1)
        self.assertEqual(response.data["resolved_bugs"], 1)
        self.assertEqual(response.data["overdue"], 1)
        self.assertEqual(response.data["by_priority"]["critical"], 1)
        response = self.client.get(
            f"/api/tickets/?project={self.project.pk}&priority=critical&search=open"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["title"], "Open critical bug")
        response = self.client.get(f"/api/activity/?project={self.project.pk}")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["results"])
