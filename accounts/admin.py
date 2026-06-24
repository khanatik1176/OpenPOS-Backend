from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.core.exceptions import PermissionDenied

from .models import Role, User


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "slug")
    search_fields = ("name", "slug")
    readonly_fields = ("slug",)

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("email", "username", "role", "is_staff", "is_superuser", "is_active")
    list_filter = ("role", "is_staff", "is_superuser", "is_active")
    search_fields = ("email", "username", "first_name", "last_name")
    ordering = ("email",)

    fieldsets = UserAdmin.fieldsets + (
        ("OpenPOS", {"fields": ("role", "phone", "avatar")}),
    )

    def get_add_fieldsets(self, request):
        fieldsets = super().get_add_fieldsets(request)
        if not request.user.is_superuser:
            return fieldsets
        return fieldsets + (
            ("OpenPOS", {"fields": ("role", "phone")}),
        )

    def get_fieldsets(self, request, obj=None):
        fieldsets = super().get_fieldsets(request, obj)
        return fieldsets

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "role" and request.user.is_superuser:
            kwargs["queryset"] = Role.objects.filter(slug__in=["admin", "user"])
        elif db_field.name == "role":
            kwargs["queryset"] = Role.objects.filter(slug="user")
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def save_model(self, request, obj, form, change):
        if not change and request.user.is_superuser:
            if obj.role.slug not in ("admin", "user"):
                raise PermissionDenied("Superadmin can only create admin or user accounts.")
            if obj.role.slug == "admin":
                obj.is_staff = True
        if obj.is_superuser:
            superadmin_role = Role.objects.filter(slug="superadmin").first()
            if superadmin_role:
                obj.role = superadmin_role
        super().save_model(request, obj, form, change)

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        if obj and obj.is_superuser and not request.user.is_superuser:
            return False
        return super().has_change_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        if obj and obj.is_superuser:
            return False
        return request.user.is_superuser
