from typing import Any
from .models import AuditEvent

def client_ip(request):
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")

def audit_log(event_type: str, request=None, actor=None, target_user=None, target_ppid="", status="SUCCEEDED", metadata: dict[str, Any] | None = None):
    if actor is None and request is not None and getattr(request, "user", None) and request.user.is_authenticated:
        actor = request.user
    AuditEvent.objects.create(
        actor=actor,
        event_type=event_type,
        status=status,
        target_user=target_user,
        target_ppid=target_ppid,
        ip_address=client_ip(request) if request else None,
        user_agent=request.META.get("HTTP_USER_AGENT", "")[:512] if request else "",
        metadata=metadata or {},
    )