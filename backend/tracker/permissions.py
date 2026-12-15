from rest_framework.permissions import BasePermission

from .models import Membership


def membership_for(user, project):
    if not user.is_authenticated:
        return None
    return Membership.objects.filter(project=project, user=user).first()


class IsProjectMember(BasePermission):
    def has_object_permission(self, request, view, obj):
        project = getattr(obj, "project", obj)
        return membership_for(request.user, project) is not None
