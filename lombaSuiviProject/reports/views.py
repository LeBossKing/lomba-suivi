import os
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.models import User
from accounts.permissions import IsAdminRole, IsClinicianRole
from audit.models import AuditEvent
from audit.services import audit_log
from linking.services import clinician_has_patient
from reports.models import ReportRequest
from reports.serializers import ReportRequestSerializer
from reports.tasks import generate_report_task

# Create your views here.
def can_access_patient(user, patient):
    if user.role == User.Role.ADMIN:
        return True
    if user.role == User.Role.CLINICIAN:
        return clinician_has_patient(user, patient)
    return False

class ReportRequestCreateView(APIView):
    def post(self, request, ppid: str):
        patient = get_object_or_404(__import__("accounts.models", fromlist=["PatientProfile"]).PatientProfile, ppid=ppid)
        if not can_access_patient(request.user, patient):
            audit_log(AuditEvent.EventType.ACCESS_DENIED, request=request, target_ppid=ppid, status=AuditEvent.Status.BLOCKED)
            return Response({"detail": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        serializer = ReportRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        rr = ReportRequest.objects.create(patient=patient, requested_by=request.user, format=serializer.validated_data["format"])
        generate_report_task.delay(rr.id)
        audit_log(AuditEvent.EventType.REPORT_REQUESTED, request=request, target_ppid=ppid, metadata={"report_request_id": rr.id, "format": rr.format})
        return Response({"id": rr.id, "statud": rr.status}, status=status.HTTP_202_ACCEPTED)
    
class ReportRequestDetailView(APIView):
    def get(self, request, report_id: int):
        rr = get_object_or_404(ReportRequest.objects.select_related("patient"), id=report_id)
        if not can_access_patient(request.user, rr.patient):
            return Response({"detail": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        return Response({
            "id": rr.id,
            "ppid": rr.patient.ppid,
            "format": rr.format,
            "status": rr.status,
            "created_at": rr.created_at,
            "completed_at": rr.completed_at,
        })
    
class ReportDownloadView(APIView):
    def get(self, request, report_id: int):
        rr = get_object_or_404(ReportRequest.objects.select_related("patient"), id=report_id)
        if not can_access_patient(request.user, rr.patient):
            return Response({"detail":"Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        if rr.status != ReportRequest.Status.GENERATED or not rr.file_path or not os.path.exists(rr.file_path):
            raise Http404("File not available.")
        audit_log(AuditEvent.EventType.REPORT_DOWNLOADED, requested=request, target_ppid=rr.patient.ppid, metadata={"report_request_id": rr.id})
        return FileResponse(open(rr.file_path, "rb"), as_attachment=True, filename=os.path.basename(rr.file_path))