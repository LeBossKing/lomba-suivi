from django.db import models

# Create your models here.
class ProgramPrescription(models.Model):
    patient = models.ForeignKey("accounts.PatientProfile", on_delete=models.CASCADE, related_name="program_prescriptions")
    prescribed_by = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="programs_prescribed")
    title = models.CharField(max_length=200, default="LBP Program")
    exercise_items = models.JSONField(default=list)
    frequency_per_week = models.PositiveIntegerField(default=3)
    repetitions = models.CharField(max_length=100, blank=True)
    duration_minutes = models.PositiveIntegerField(null=True, blank=True)
    progression_notes = models.TextField(blank=True)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]