from django.db import models

# Create your models here.
class ReportRequest(models.Model):
    class Format(models.TextChoices):
        PDF = "PDF"
        CSV = "CSV"

    class Status(models.TextChoices):
        REQUESTED = "REQUESTED"
        PROGRESSING = "PROGRESSING"
        GENERATED = "GENERATED"
        FAILED = "FAILED"
        
    patient = models.ForeignKey("accounts.PatientProfile", on_delete=models.CASCADE, related_name="report_requests")
    requested_by = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="report_requests")
    format = models.CharField(max_length=8, choices=Format.choices)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.REQUESTED)
    file_path = models.CharField(max_length=500, blank=True)
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]