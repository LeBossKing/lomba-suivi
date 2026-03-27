from django.db import models

# Create your models here.
class AlertRule(models.Model):
    clinician = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="alert_rules")
    patient = models.ForeignKey("accounts.PatientProfile", on_delete=models.CASCADE, related_name="alert_rules")
    nrs_threshold = models.PositiveSmallIntegerField(null=True, blank=True)
    odi_threshold = models.PositiveSmallIntegerField(null=True, blank=True)
    adherence_min_pct = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    adherence_window_days = models.PositiveIntegerField(default=7)
    active = models.BooleanField(default=True)
    upadted_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["clinician", "patient"], name="uniq_alert_rule_per_clinician_patient")
        ]

class AlertEvent(models.Model):
    class Status(models.TextChoices):
        NEW = "NEW"
        ACKNOWLEDGED = "ACKNOWLEDGED"
        RESOLVED = "RESOLVED"

    patient = models.ForeignKey("accounts.PatientProfile", on_delete=models.CASCADE, related_name="alert_events")
    clinician = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="alert_event")
    rule = models.ForeignKey(AlertRule, null=True, blank=True, on_delete=models.SET_NULL)
    reason = models.CharField(max_length=64)
    details = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.NEW)
    triggered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-triggered_at"]