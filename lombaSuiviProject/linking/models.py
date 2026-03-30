from django.db import models
from django.utils import timezone

# Create your models here.
class InvitationCode(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE"
        CONSUMED = "CONSUMED"
        EXPIRED = "EXPIRED"

    code_hash = models.CharField(max_length=64, unique=True)
    issued_by = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="issued_invitation_codes")
    expires_at = models.DateTimeField()
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.ACTIVE)
    consumed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_usable(self) -> bool:
        return self.status == self.Status.ACTIVE and self.expires_at > timezone.now()
    
class ClinicianPatientLink(models.Model):
    clinician = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="patient_links")
    patient = models.ForeignKey("accounts.PatientProfile", on_delete=models.CASCADE, related_name="clinician_links")
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["clinician", "patient"], name="uniq_clinician_patient_link")
        ]