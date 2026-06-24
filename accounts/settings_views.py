from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers, viewsets
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated

from accounts.models import Role
from accounts.permissions import IsAdmin, IsSuperAdmin
from accounts.serializers import RoleSerializer
from core.audit import log_audit

User = get_user_model()


class ManagedUserSerializer(serializers.ModelSerializer):
    role = RoleSerializer(read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "username",
            "first_name",
            "last_name",
            "role",
            "is_active",
            "date_joined",
        ]


class CreateManagedUserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    role = serializers.ChoiceField(choices=["admin", "user"], write_only=True)

    class Meta:
        model = User
        fields = [
            "email",
            "username",
            "first_name",
            "last_name",
            "password",
            "role",
        ]

    def validate_role(self, value):
        request = self.context.get("request")
        actor = request.user if request else None

        if actor and actor.is_superadmin:
            if value not in ("admin", "user"):
                raise ValidationError("Superadmin can only create admin or user accounts.")
        elif actor and actor.role.slug == "admin":
            if value != "user":
                raise ValidationError("Admin can only create user accounts.")
        return value

    def create(self, validated_data):
        role_slug = validated_data.pop("role")
        password = validated_data.pop("password")
        role = Role.objects.get(slug=role_slug)

        user = User.objects.create_user(
            **validated_data,
            role=role,
            is_staff=role_slug == "admin",
        )
        user.set_password(password)
        user.save()
        return user


class UpdateManagedUserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, allow_blank=True)
    role = serializers.ChoiceField(
        choices=["admin", "user"],
        required=False,
        write_only=True,
    )

    class Meta:
        model = User
        fields = [
            "email",
            "username",
            "first_name",
            "last_name",
            "password",
            "role",
            "is_active",
        ]

    def validate_role(self, value):
        request = self.context.get("request")
        actor = request.user if request else None

        if actor and actor.is_superadmin:
            if value not in ("admin", "user"):
                raise ValidationError("Superadmin can only assign admin or user roles.")
        elif actor and actor.role.slug == "admin":
            if value != "user":
                raise ValidationError("Admin can only assign the user role.")
        return value

    def validate_password(self, value):
        if not value:
            return None
        validate_password(value)
        return value

    def update(self, instance, validated_data):
        role_slug = validated_data.pop("role", None)
        password = validated_data.pop("password", None)

        if role_slug:
            role = Role.objects.get(slug=role_slug)
            instance.role = role
            instance.is_staff = role_slug == "admin"

        if password:
            instance.set_password(password)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()
        return instance


class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticated, IsAdmin]

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAuthenticated(), IsSuperAdmin()]
        return super().get_permissions()

    def perform_create(self, serializer):
        instance = serializer.save()
        log_audit(self.request, "create", instance)

    def perform_update(self, serializer):
        instance = serializer.instance
        if instance.slug in ("superadmin", "admin", "user"):
            new_slug = serializer.validated_data.get("slug")
            if new_slug and new_slug != instance.slug:
                raise ValidationError("System role slugs cannot be changed.")
        instance = serializer.save()
        log_audit(self.request, "update", instance)

    def perform_destroy(self, instance):
        if instance.slug in ("superadmin", "admin", "user"):
            raise ValidationError("System roles cannot be deleted.")
        log_audit(self.request, "delete", instance)
        instance.delete()


class ManagedUserViewSet(viewsets.ModelViewSet):
    serializer_class = ManagedUserSerializer
    permission_classes = [IsAuthenticated, IsAdmin]

    def get_queryset(self):
        return User.objects.select_related("role").filter(
            role__slug__in=["admin", "user"],
        )

    def get_serializer_class(self):
        if self.action == "create":
            return CreateManagedUserSerializer
        if self.action in ("update", "partial_update"):
            return UpdateManagedUserSerializer
        return ManagedUserSerializer

    def get_permissions(self):
        if self.action == "create":
            return [IsAuthenticated(), IsAdmin()]
        if self.action in ("update", "partial_update", "destroy"):
            return [IsAuthenticated(), IsAdmin()]
        return super().get_permissions()

    def _ensure_can_manage(self, target_user):
        actor = self.request.user
        if actor.is_superadmin:
            return
        if target_user.role.slug == "admin":
            raise PermissionDenied("Admin cannot manage other admin accounts.")
        if actor.role.slug != "admin":
            raise PermissionDenied("You do not have permission to manage this user.")

    def perform_create(self, serializer):
        instance = serializer.save()
        log_audit(self.request, "create", instance)

    def perform_update(self, serializer):
        self._ensure_can_manage(serializer.instance)
        instance = serializer.save()
        log_audit(self.request, "update", instance)

    def perform_destroy(self, instance):
        self._ensure_can_manage(instance)
        log_audit(self.request, "delete", instance)
        instance.delete()
