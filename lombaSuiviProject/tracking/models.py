from django.db import models

# Create your models here.
class NRSRecord(models.Model):
    patient = models.ForeignKey("accounts.PatientProfile", on_delete=models.CASCADE, related_name="nrs_records")
    value = models.PositiveSmallIntegerField()
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-recorded_at"]

class ODIAssessment(models.Model):
    patient = models.ForeignKey("accounts.PatientProfile", on_delete=models.CASCADE, related_name="odi_assessments")
    answers = models.JSONField()
    total_score = models.DecimalField(max_digits=5, decimal_places=2)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-recorded_at"]

class AdherenceEvent(models.Model):
    patient = models.ForeignKey("accounts.PatientProfile", on_delete=models.CASCADE, related_name="adherence_events")
    session_date = models.DateField()
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-recorded_at"]