from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from .middleware import current_actor
from .models import Activity, Ticket


TRACKED_FIELDS = ("status", "priority", "assignee_id")


def display_value(field, value):
    if field == "assignee_id":
        if not value:
            return "Unassigned"
        from django.contrib.auth import get_user_model

        user = get_user_model().objects.filter(pk=value).first()
        return user.get_full_name() or user.username if user else "Unknown"
    if field == "status":
        return Ticket.Status(value).label
    if field == "priority":
        return Ticket.Priority(value).label
    return str(value or "")


@receiver(pre_save, sender=Ticket)
def remember_ticket_changes(sender, instance, **kwargs):
    if not instance.pk:
        instance._tracked_changes = {}
        return
    previous = sender.objects.filter(pk=instance.pk).values(*TRACKED_FIELDS).first()
    instance._tracked_changes = {
        field: (previous[field], getattr(instance, field))
        for field in TRACKED_FIELDS
        if previous and previous[field] != getattr(instance, field)
    }


@receiver(post_save, sender=Ticket)
def record_ticket_changes(sender, instance, created, **kwargs):
    actor = current_actor.get() or (instance.created_by if created else None)
    if created:
        Activity.objects.create(
            ticket=instance,
            actor=actor,
            field="created",
            new_value=instance.title,
        )
        return
    for field, (old_value, new_value) in getattr(instance, "_tracked_changes", {}).items():
        Activity.objects.create(
            ticket=instance,
            actor=actor,
            field=field.removesuffix("_id"),
            old_value=display_value(field, old_value),
            new_value=display_value(field, new_value),
        )
