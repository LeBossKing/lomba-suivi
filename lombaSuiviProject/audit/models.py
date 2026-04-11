from django.db import models
from django.conf import settings

class AuditEvent(models.Model):
    class EventType(models.TextChoices):
        LOGIN_SUCCEEDED = "LOGIN_SUCCEEDED"
        LOGIN_FAILED = "LOGIN_FAILED"
        LOGIN_LOCKED = "LOGIN_LOCKED"
        ACCOUNT_CREATED = "ACCOUNT_CREATED"
        CONSENT_ACCEPTED = "CONSENT_ACCEPTED"
        CONSENT_REJECTED = "CONSENT_REJECTED"
        INVITATION_CREATED = "INVITATION_CREATED"
        INVITATION_CONSUMED = "INVITATION_CONSUMED"
        INVITATION_FAILED = "INVITATION_FAILED"
        PATIENT_LINKED = "PATIENT_LINKED"
        PPID_ACCESSED = "PPID_ACCESSED"
        NRS_RECORDED = "NRS_RECORDED"
        ODI_RECORDED = "ODI_RECORDED"
        ADHERENCE_RECORDED = "ADHERENCE_RECORDED"
        PROGRAM_UPDATED = "PROGRAM_UPDATED"
        ALERT_RULE_CHANGED = "ALERT_RULE_CHANGED"
        ALERT_TRIGGERED = "ALERT_TRIGGERED"
        ALERTS_VIEWED = "ALERTS_VIEWED"
        REPORT_REQUESTED = "REPORT_REQUESTED"
        REPORT_GENERATED = "REPORT_GENERATED"
        REPORT_FAILED = "REPORT_FAILED"
        REPORT_DOWNLOADED = "REPORT_DOWNLOADED"
        ADMIN_CLINICIAN_CREATED = "ADMIN_CLINICIAN_CREATED"
        ADMIN_CLINICIAN_UPDATED = "ADMIN_CLINICIAN_UPDATED"
        ACCESS_DENIED = "ACCESS_DENIED"

    class Status(models.TextChoices):
        SUCCEEDED = 'SUCCEEDED'
        FAILED = 'FAILED'
        BLOCKED = 'BLOCKED'

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="audit_target_events",
    )
    
    # Add these three missing fields:
    target_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="audit_events_received",
    )
    event_type = models.CharField(max_length=64, choices=EventType.choices)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.SUCCEEDED)
    
    target_ppid = models.CharField(max_length=32, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=512, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']