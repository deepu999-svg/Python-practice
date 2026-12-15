from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from .models import Activity, Comment, Membership, Project, Ticket


User = get_user_model()


class UserSummarySerializer(serializers.ModelSerializer):
    display_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "username", "email", "display_name"]

    def get_display_name(self, user):
        return user.get_full_name() or user.username


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    email = serializers.EmailField(required=True)

    class Meta:
        model = User
        fields = ["id", "username", "email", "password"]
        read_only_fields = ["id"]

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("An account already uses this email.")
        return value

    def validate_password(self, value):
        try:
            validate_password(value)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(exc.messages) from exc
        return value

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class MembershipSerializer(serializers.ModelSerializer):
    user = UserSummarySerializer(read_only=True)
    email = serializers.EmailField(write_only=True)

    class Meta:
        model = Membership
        fields = ["id", "user", "email", "role", "joined_at"]
        read_only_fields = ["id", "joined_at"]

    def create(self, validated_data):
        email = validated_data.pop("email").lower()
        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist as exc:
            raise serializers.ValidationError(
                {"email": "No account exists for this email. Ask them to register first."}
            ) from exc
        membership, created = Membership.objects.get_or_create(
            project=self.context["project"],
            user=user,
            defaults={"role": validated_data.get("role", Membership.Role.DEVELOPER)},
        )
        if not created:
            raise serializers.ValidationError({"email": "This user is already a project member."})
        return membership


class ProjectSerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()
    members = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = ["id", "name", "description", "created_at", "role", "members"]
        read_only_fields = ["id", "created_at", "role", "members"]

    def get_role(self, project):
        user = self.context["request"].user
        return Membership.objects.get(project=project, user=user).role

    def get_members(self, project):
        memberships = project.memberships.select_related("user")
        return MembershipSerializer(memberships, many=True).data

    def create(self, validated_data):
        project = Project.objects.create(created_by=self.context["request"].user, **validated_data)
        Membership.objects.create(
            project=project,
            user=self.context["request"].user,
            role=Membership.Role.ADMIN,
        )
        return project


class TicketSerializer(serializers.ModelSerializer):
    assignee = UserSummarySerializer(read_only=True)
    assignee_id = serializers.PrimaryKeyRelatedField(
        source="assignee",
        queryset=User.objects.all(),
        required=False,
        allow_null=True,
        write_only=True,
    )
    created_by = UserSummarySerializer(read_only=True)
    project = serializers.PrimaryKeyRelatedField(read_only=True)
    comments_count = serializers.IntegerField(source="comments.count", read_only=True)

    class Meta:
        model = Ticket
        fields = [
            "id",
            "project",
            "title",
            "description",
            "status",
            "priority",
            "issue_type",
            "assignee",
            "assignee_id",
            "due_date",
            "order",
            "created_by",
            "created_at",
            "updated_at",
            "comments_count",
        ]
        read_only_fields = ["id", "created_by", "created_at", "updated_at"]

    def validate(self, attrs):
        project = self.context.get("project") or getattr(self.instance, "project", None)
        assignee = attrs.get("assignee", getattr(self.instance, "assignee", None))
        if assignee and project and not Membership.objects.filter(
            project=project, user=assignee
        ).exists():
            raise serializers.ValidationError(
                {"assignee_id": "Assignee must belong to this project."}
            )
        return attrs


class CommentSerializer(serializers.ModelSerializer):
    author = UserSummarySerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ["id", "ticket", "author", "body", "created_at"]
        read_only_fields = ["id", "ticket", "author", "created_at"]


class ActivitySerializer(serializers.ModelSerializer):
    actor = UserSummarySerializer(read_only=True)
    ticket_title = serializers.CharField(source="ticket.title", read_only=True)

    class Meta:
        model = Activity
        fields = [
            "id",
            "ticket",
            "ticket_title",
            "actor",
            "field",
            "old_value",
            "new_value",
            "created_at",
        ]
