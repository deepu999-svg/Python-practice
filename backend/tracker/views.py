from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Case, Count, IntegerField, Q, When
from django.shortcuts import get_object_or_404
from django.utils.timezone import localdate
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.generics import CreateAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .filters import TicketFilter
from .middleware import actor_context
from .models import Activity, Comment, Membership, Project, Ticket
from .permissions import IsProjectMember, membership_for
from .serializers import (
    ActivitySerializer,
    CommentSerializer,
    MembershipSerializer,
    ProjectSerializer,
    RegisterSerializer,
    TicketSerializer,
    UserSummarySerializer,
)


User = get_user_model()


def reorder_ticket(project, ticket, status_value, position):
    destination = list(
        Ticket.objects.filter(project=project, status=status_value)
        .exclude(pk=ticket.pk)
        .order_by("order", "created_at", "pk")
    )
    target_index = min(max(position, 0), len(destination))
    destination.insert(target_index, ticket)
    for index, item in enumerate(destination):
        if item.order != index:
            Ticket.objects.filter(pk=item.pk).update(order=index)
            item.order = index


def normalize_column(project, status_value):
    for index, ticket in enumerate(
        Ticket.objects.filter(project=project, status=status_value).order_by(
            "order", "created_at", "pk"
        )
    ):
        if ticket.order != index:
            Ticket.objects.filter(pk=ticket.pk).update(order=index)


class RegisterView(CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class CurrentUserView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSummarySerializer(request.user).data)


class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_queryset(self):
        return Project.objects.filter(memberships__user=self.request.user).distinct()

    def perform_update(self, serializer):
        project = self.get_object()
        if membership_for(self.request.user, project).role != Membership.Role.ADMIN:
            raise PermissionDenied("Only project admins can update project settings.")
        serializer.save()

    def perform_destroy(self, instance):
        if membership_for(self.request.user, instance).role != Membership.Role.ADMIN:
            raise PermissionDenied("Only project admins can delete a project.")
        instance.delete()

    @action(detail=True, methods=["get", "post"], url_path="members")
    def members(self, request, pk=None):
        project = self.get_object()
        membership = membership_for(request.user, project)
        if request.method == "GET":
            return Response(MembershipSerializer(project.memberships.select_related("user"), many=True).data)
        if membership.role != Membership.Role.ADMIN:
            raise PermissionDenied("Only project admins can add members.")
        serializer = MembershipSerializer(
            data=request.data,
            context={"request": request, "project": project},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["get"])
    def analytics(self, request, pk=None):
        project = self.get_object()
        tickets = Ticket.objects.filter(project=project)
        summary = tickets.aggregate(
            open_bugs=Count(
                Case(
                    When(issue_type=Ticket.Type.BUG, then=1),
                    output_field=IntegerField(),
                ),
                filter=~Q(status=Ticket.Status.DONE),
            ),
            resolved_bugs=Count(
                Case(
                    When(issue_type=Ticket.Type.BUG, then=1),
                    output_field=IntegerField(),
                ),
                filter=Q(status=Ticket.Status.DONE),
            ),
            overdue=Count(
                "id",
                filter=Q(due_date__lt=localdate()) & ~Q(status=Ticket.Status.DONE),
            ),
        )
        summary["by_priority"] = {
            priority: tickets.filter(priority=priority).count()
            for priority, _ in Ticket.Priority.choices
        }
        summary["open_bugs"] = summary["open_bugs"] or 0
        summary["resolved_bugs"] = summary["resolved_bugs"] or 0
        summary["overdue"] = summary["overdue"] or 0
        return Response(summary)


class TicketViewSet(viewsets.ModelViewSet):
    serializer_class = TicketSerializer
    permission_classes = [IsAuthenticated, IsProjectMember]
    filterset_class = TicketFilter
    search_fields = ["title", "description"]
    ordering_fields = ["order", "created_at", "due_date", "priority"]
    ordering = ["status", "order", "created_at"]

    def get_queryset(self):
        queryset = Ticket.objects.select_related("project", "assignee", "created_by").prefetch_related(
            "comments"
        )
        project_id = self.request.query_params.get("project")
        if project_id:
            return queryset.filter(project_id=project_id, project__memberships__user=self.request.user)
        return queryset.filter(project__memberships__user=self.request.user)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        project_id = self.request.data.get("project") or self.request.query_params.get("project")
        if project_id:
            project = Project.objects.filter(
                pk=project_id, memberships__user=self.request.user
            ).first()
            if project:
                context["project"] = project
        elif self.action in ("update", "partial_update"):
            context["project"] = self.get_object().project
        return context

    def perform_create(self, serializer):
        project_id = self.request.data.get("project")
        project = get_object_or_404(Project, pk=project_id)
        membership = membership_for(self.request.user, project)
        if not membership:
            raise PermissionDenied("You are not a member of this project.")
        target_status = serializer.validated_data.get("status", Ticket.Status.BACKLOG)
        with transaction.atomic():
            Project.objects.select_for_update().get(pk=project.pk)
            order = (
                serializer.validated_data.get("order")
                if "order" in self.request.data
                else None
            )
            if order is None:
                order = Ticket.objects.filter(project=project, status=target_status).count()
            with actor_context(self.request.user):
                ticket = serializer.save(
                    project=project,
                    created_by=self.request.user,
                    order=order,
                )
            reorder_ticket(project, ticket, target_status, order)

    def perform_update(self, serializer):
        ticket = self.get_object()
        project = ticket.project
        previous_status = ticket.status
        serializer.context["project"] = project
        target_status = serializer.validated_data.get("status", ticket.status)
        target_order = serializer.validated_data.get("order")
        with transaction.atomic():
            Project.objects.select_for_update().get(pk=project.pk)
            if target_order is None and target_status != previous_status:
                target_order = Ticket.objects.filter(
                    project=project, status=target_status
                ).count()
            with actor_context(self.request.user):
                updated = serializer.save(
                    **({"order": target_order} if target_order is not None else {})
                )
            if target_order is not None:
                reorder_ticket(project, updated, target_status, target_order)
                if previous_status != target_status:
                    normalize_column(project, previous_status)

    def perform_destroy(self, instance):
        membership = membership_for(self.request.user, instance.project)
        if membership.role != Membership.Role.ADMIN:
            raise PermissionDenied("Only project admins can delete tickets.")
        instance.delete()


class CommentViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, viewsets.GenericViewSet):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated]

    def get_ticket(self):
        return get_object_or_404(
            Ticket.objects.filter(project__memberships__user=self.request.user),
            pk=self.request.query_params.get("ticket") or self.request.data.get("ticket"),
        )

    def get_queryset(self):
        queryset = Comment.objects.select_related("author", "ticket")
        ticket_id = self.request.query_params.get("ticket")
        return queryset.filter(
            ticket__project__memberships__user=self.request.user,
            **({"ticket_id": ticket_id} if ticket_id else {}),
        )

    def perform_create(self, serializer):
        ticket = self.get_ticket()
        serializer.save(ticket=ticket, author=self.request.user)


class ActivityViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    serializer_class = ActivitySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Activity.objects.select_related("actor", "ticket")
        ticket_id = self.request.query_params.get("ticket")
        project_id = self.request.query_params.get("project")
        queryset = queryset.filter(
            ticket__project__memberships__user=self.request.user,
            **({"ticket_id": ticket_id} if ticket_id else {}),
        )
        if project_id:
            queryset = queryset.filter(ticket__project_id=project_id)
        return queryset
