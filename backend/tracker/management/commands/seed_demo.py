import os
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils.timezone import localdate

from tracker.models import Activity, Comment, Membership, Project, Ticket


class Command(BaseCommand):
    help = "Create an example workspace and demo users."

    def handle(self, *args, **options):
        user_model = get_user_model()
        password = os.getenv("DEMO_PASSWORD", "DemoPass123!")
        admin, _ = user_model.objects.get_or_create(
            username="demo",
            defaults={"email": "demo@example.com", "first_name": "Morgan"},
        )
        admin.email = "demo@example.com"
        admin.first_name = "Morgan"
        admin.set_password(password)
        admin.save()
        developer, _ = user_model.objects.get_or_create(
            username="sam",
            defaults={"email": "sam@example.com", "first_name": "Sam"},
        )
        developer.email = "sam@example.com"
        developer.first_name = "Sam"
        developer.set_password(password)
        developer.save()

        project, _ = Project.objects.get_or_create(
            name="Acme Platform",
            defaults={
                "description": "A demo workspace for planning, triaging, and shipping software.",
                "created_by": admin,
            },
        )
        Membership.objects.update_or_create(
            project=project, user=admin, defaults={"role": Membership.Role.ADMIN}
        )
        Membership.objects.update_or_create(
            project=project, user=developer, defaults={"role": Membership.Role.DEVELOPER}
        )

        samples = [
            {
                "title": "Login form accepts expired session",
                "description": "Users see a blank page after their session expires. Show the sign-in prompt instead.",
                "status": Ticket.Status.BACKLOG,
                "priority": Ticket.Priority.HIGH,
                "issue_type": Ticket.Type.BUG,
                "assignee": developer,
                "due_date": localdate() + timedelta(days=2),
            },
            {
                "title": "Add request retry for flaky network",
                "description": "Retry safe GET requests with exponential backoff and a clear loading state.",
                "status": Ticket.Status.IN_PROGRESS,
                "priority": Ticket.Priority.MEDIUM,
                "issue_type": Ticket.Type.FEATURE,
                "assignee": developer,
                "due_date": localdate() + timedelta(days=5),
            },
            {
                "title": "Export report returns a 500",
                "description": "The CSV export fails when a project has no due dates. Stack trace points to the date formatter.",
                "status": Ticket.Status.CODE_REVIEW,
                "priority": Ticket.Priority.CRITICAL,
                "issue_type": Ticket.Type.BUG,
                "assignee": admin,
                "due_date": localdate() - timedelta(days=1),
            },
            {
                "title": "Document local setup",
                "description": "Add a short local developer setup guide.",
                "status": Ticket.Status.DONE,
                "priority": Ticket.Priority.LOW,
                "issue_type": Ticket.Type.CHORE,
                "assignee": None,
                "due_date": None,
            },
        ]
        for position, sample in enumerate(samples):
            ticket, created = Ticket.objects.get_or_create(
                project=project,
                title=sample["title"],
                defaults={
                    **sample,
                    "order": position,
                    "created_by": admin,
                },
            )
            if created:
                Comment.objects.create(
                    ticket=ticket,
                    author=developer,
                    body="I can reproduce this locally. I’ll share a fix for review shortly.",
                )
            Activity.objects.filter(
                ticket=ticket, field="created", actor__isnull=True
            ).update(actor=admin)
        self.stdout.write(self.style.SUCCESS("Demo workspace is ready."))
        self.stdout.write(f"Admin login: demo / {password}")
        self.stdout.write(f"Developer login: sam / {password}")
