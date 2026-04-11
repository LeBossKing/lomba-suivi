from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from common.utils import generate_ppid

# Create your models here.
class User(AbstractUser):
    class Role(models.TextChoices):
        PATIENT = 'PATIENT'
        CLINICIAN = 'CLINICIAN'
        ADMIN = 'ADMIN'
    
    role = models.CharField(max_length=16, choices=Role.choices, default=Role.PATIENT)

    def save(self, *args, **kwargs):
        if self.is_superuser and not self.role:
            self.role = "ADMIN"
        super().save(*args, **kwargs)

class PatientProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='patient_profile')
    ppid = models.CharField(max_length=32, unique=True, default=generate_ppid, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

class ClinicianProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='clinician_profile')
    created_at = models.DateTimeField(auto_now_add=True)

class LoginLockout(models.Model):
    username = models.CharField(max_length=150, unique=True)
    failed_attempts = models.PositiveIntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def is_locked(self) -> bool:
        return bool(self.locked_until and self.locked_until > timezone.now())