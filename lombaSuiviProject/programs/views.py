from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.permissions import IsClinician, IsPatient
from audit.models import AuditEvent
from audit.services import audit_log
from linking.services import clinician_has_patient
from programs.models import ProgramPrescription
from programs.serializers import ProgramPrescriptionSerializer

# Create your views here.
class PatientCurrentProgramView(APIView):
    permission_classes = [IsPatient]

    def get(self, request):
        program = ProgramPrescription.objects.filter(patient=request.user.patient_profile, active=True).first()
        if not program:
            return Response({"detail": "No active program."}, status=status.HTTP_404_NOT_FOUND)
        return Response({
            "title": program.title,
            "exercise_items": program.exercise_items,
            "frequency_per_week": program.frequency_per_week,
            "repetitions": program.repetitions,
            "duration_minutes": program.duration_minutes,
            "progression_notes": program.progression_notes,
            "updated_at": program.updated_at,
        })
    
class ClinicianProgramUpsertView(APIView):
    permission_classes = [IsClinician]

    def put(self, request, ppid: str):
        patient = get_object_or_404(__import__("accounts.models", fromlist=["PatientProfile"]).PatientProfile, ppid=ppid)
        if not clinician_has_patient(request.user ,patient):
            audit_log(AuditEvent.EventType.ACCESS_DENIED, request=request, target_ppid=ppid, status=AuditEvent.Status.BLOCKED)
            return Response({"detail": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        serializer = ProgramPrescriptionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ProgramPrescription.objects.filter(patient=patient, active=True).update(active=False)
        program = ProgramPrescription.objects.create(patient=patient, prescribed_by=request.user, **serializer.validated_data)
        audit_log(AuditEvent.EventType.PROGRAM_UPDATED, request=request, target_ppid=ppid)
        return Response({"id": program.id, "active": program.active}, status=status.HTTP_200_OK)