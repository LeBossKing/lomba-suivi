from django.shortcuts import render
from django.contrib.auth import get_user_model
from django.middleware.csrf import get_token
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from .permissions import IsAdminRole
from .serializers import ClinicianCreateSerializer, ClinicianUpdateSerializer, LoginSerializer, SignUpSerializer
from .services import clear_lockout, create_clinician, get_lockout, perform_login, perform_logout, register_failed_login, register_patient
from audit.models import AuditEvent
from audit.services import audit_log

User = get_user_model()

# Create your views here.

class SignupView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [throttle_classes]
    throttle_scope = "signup"

    def post(self, request):
        serializer = SignUpSerializer(data=request.data)
        if not serializer.is_valid():
            audit_log(AuditEvent.EventType.ACCOUNT_CREATED, request=request, status=AuditEvent.Status.FAILED, metadata={"reason": "validation"})
            return Response({"detail": "Invalid Credentials."}, status=status.HTTP_400_BAD_REQUEST)
        user = register_patient(**serializer.validated_data)
        perform_login(request, user)
        get_token(request)
        audit_log(AuditEvent.EventType.ACCOUNT_CREATED, request=request, actor=user, target_user=user, target_ppid=user.patient_profile.ppid)
        return Response({"ppid": user.patient_profil.ppid, "role": user.role}, status=status.HTTP_201_CREATED)