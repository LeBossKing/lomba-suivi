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
    throttle_classes = [ScopedRateThrottle]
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
        return Response({"ppid": user.patient_profile.ppid, "role": user.role}, status=status.HTTP_201_CREATED)

class LoginView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    def post(self, request):
        username = request.data.get("username", "")
        lockout = get_lockout(username) if username else None
        if lockout and lockout.is_locked():
            audit_log(AuditEvent.EventType.LOGIN_LOCKED, request=request, status=AuditEvent.Status.BLOCKED, metadata={"username":username})
            return Response({"detail": "Invalid credentials."}, status=status.HTTP_401_UNAUTHORIZED)
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            lockout = register_failed_login(username) if username else None
            event = AuditEvent.EventType.LOGIN_LOCKED if lockout and lockout.is_locked() else AuditEvent.EventType.LOGIN_FAILED
            state = AuditEvent.Status.BLOCKED if lockout and lockout.is_locked() else AuditEvent.Status.FAILED
            audit_log(event, request=request, status=state, metadata={"username":username})
            return Response({"detail":"Invalid credentials."}, status=status.HTTP_401_UNAUTHORIZED)
        user = serializer.validated_data["user"]
        clear_lockout(username)
        perform_login(request, user)
        get_token(request)
        target_ppid = user.patient_profile.ppid if user.role == User.Role.PATIENT and hasattr(user, "patient_profile") else ""
        audit_log(AuditEvent.EventType.LOGIN_SUCCEEDED, request=request, actor=user, target_user=user, target_ppid=target_ppid)
        return Response({"role": user.role}, status=status.HTTP_200_OK)

class LogoutView(APIView):
    def post(self, request):
        perform_logout(request)
        return Response(status=status.HTTP_200_OK)

class MePPIDView(APIView):
    def get(self, request):
        if request.user.role != User.Role.PATIENT:
            return Response({"detail":"Forbidden"}, status=status.HTTP_403_FORBIDDEN)
        return Response({"ppid": request.user.patient_profile.ppid})

class AdminClinicianListCreateView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        data = list(User.objects.filter(role=User.Role.CLINICIAN).values("id", "username", "is_active", "date_joined"))
        return Response(data)

    def post(self, request):
        serializer = ClinicianCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = create_clinician(**serializer.validated_data)
        audit_log(AuditEvent.EventType.ADMIN_CLINICIAN_CREATED, request=request, target_user=user, metadata={"username": user.username})
        return Response({"id": user.id, "username":user.username, "is_active": user.is_active}, status=status.HTTP_201_CREATED)

class AdminClinicianDetailView(APIView):
    permission_classes = [IsAdminRole]

    def patch(self, request, user_id: int):
        clinician = User.objects.get(id=user_id, role=User.Role.CLINICIAN)
        serializer = ClinicianUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True) 
        changed = []
        if "is_active" in serializer.validated_data:
            clinician.is_active = serializer.validated_data["is_active"]
            changed.append("is_active")
        if serializer.validated_data.get("password"):
            clinician.set_password(serializer.validated_data["password"])
            changed.append("password")
        clinician.save()
        audit_log(AuditEvent.EventType.ADMIN_CLINICIAN_UPDATED, request=request, target_user=clinician, metadata={"changed": changed})
        return Response({"id": clinician.id, "username": clinician.username, "is_active": clinician.is_active})