from django.contrib import admin

from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("action", "model_name", "object_repr", "user_email", "created_at")
    list_filter = ("action", "model_name", "created_at")
    search_fields = ("user_email", "object_repr", "model_name")
    readonly_fields = (
        "user",
        "user_email",
        "action",
        "model_name",
        "object_id",
        "object_repr",
        "details",
        "ip_address",
        "created_at",
    )
