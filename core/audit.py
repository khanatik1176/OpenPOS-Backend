from core.models import AuditLog


def get_client_ip(request):
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


def log_audit(request, action, instance=None, model_name="", object_id="", object_repr="", details=None):
    user = getattr(request, "user", None)
    if user and not user.is_authenticated:
        user = None

    if instance is not None:
        model_name = model_name or instance.__class__.__name__
        object_id = str(getattr(instance, "pk", ""))
        object_repr = str(instance)

    AuditLog.objects.create(
        user=user,
        user_email=getattr(user, "email", "") if user else "",
        action=action,
        model_name=model_name,
        object_id=object_id,
        object_repr=object_repr,
        details=details or {},
        ip_address=get_client_ip(request) if request else None,
    )
