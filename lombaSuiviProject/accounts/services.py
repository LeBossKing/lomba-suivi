import os
from django.contrib.auth import login, logout
from django.utils import timezone
from .models import User, PatientProfile, ClinicianProfile, LoginLockout
# from audit.models import AuditEvent
# from audit.services import audit_log