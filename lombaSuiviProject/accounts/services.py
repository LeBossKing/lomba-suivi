import os
from django.contrib.auth import login, logout
from django.utils import timezone
from .models import User, PatientProfile, ClinicianProfile, LoginLockout
from audit.models import AuditEvent
from audit.services import audit_log

def register_patient(username: str, password: str) -> User:
    user = User.objects.create_user(username=username, password=password, role=User.Role.PATIENT)
    PatientProfile.objects.create(user=user)
    return user

def create_clinician(username: str, password: str) -> User:
    user = User.objects.create_user(username=username, password=password, role=User.Role.CLINICIAN)
    ClinicianProfile.objects.create(user=user)
    return user

def get_lockout(username: str) -> LoginLockout:
    return LoginLockout.objects.get_or_create(username=username.lower())[0]

def clear_lockout(username: str) -> None:
    LoginLockout.objects.filter(username=username.lower()).update(failed_attempts=0, locked_until=None)

def register_failed_login(username: str) -> LoginLockout:
    threshold = int(os.getenv("LOGIN_LOCKOUT_THRESHOLD", "10"))
    minutes = int(os.getenv("LOGIN_LOCKOUT_MINUTES", "15"))
    record = get_lockout(username)
    record.failed_attempts += 1
    if record.failed_attempts >= threshold:
        record.locked_until = timezone.now() + timezone.timedelta(minutes=minutes)
    record.save(update_fields=["failed_attempts", "locked_until", "updated_at"])
    return record

def perform_login(request, user: User):
    login(request, user)

def perform_logout(request, user: User):
    logout(request)