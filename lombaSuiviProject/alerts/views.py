from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.permissions import IsClinician
from alerts.models import AlertEvent
from alerts.serializers import AlertRuleSerializer
from alerts.services import upsert_rule
from audit.models import AuditEvent
from audit.services import audit_log
from linking.services import clinician_has_patient

# Create your views here.
class AlertRuleUpsertView(APIView):
    permission_classes = [IsClinician]

    def put(self, request, ppid: str):
        patient = get_object_or_404(__import__("accounts.models", fromlist=["PatientProfile"]).PatientProfile, ppid=ppid)
        if not clinician_has_patient(request.user, patient):
            audit_log(AuditEvent.EventType.ACCESS_DENIED, request=request, target_ppid=ppid, status=AuditEvent.Status.BLOCKED)
            return Response({"detail":"Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        serializer = AlertRuleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        rule = upsert_rule(request.user, patient, serializer.validated_data)
        audit_log(AuditEvent.EventType.ALERT_RULE_CHANGED, request=request, target_ppid=ppid)
        return Response({
            "id": rule.id,
            "nrs_threshold": rule.nrs_threshold,
            "odi_threshold": rule.odi_threshold,
            "adherence_min_pct": rule.adherence_min_pct,
            "adherence_window_days": rule.adherence_window_days,
            "active": rule.active,
        })
    
class AlertListView(APIView):
    permission_classes = [IsClinician]

    def get(self, request, ppid: str):
        patient = get_object_or_404(__import__("accounts.models", fromlist=["PatientProfile"]).PatientProfile, ppid=ppid)
        if not clinician_has_patient(request.user, patient):
            audit_log(AuditEvent.EventType.ACCESS_DENIED, request=request, target_ppid=ppid, status=AuditEvent.Status.BLOCKED)
            return Response({"detail": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        alerts = list(AlertEvent.objects.filter(patient=patient, clinician=request.user).values("id", "reason", "details", "status", "triggered_at"))
        audit_log(AuditEvent.EventType.ALERTS_VIEWED, request=request, target_ppid=ppid)
        return Response(alerts)