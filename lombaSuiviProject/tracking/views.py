from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.permissions import IsClinician, IsPatient
from audit.models import AuditEvent
from audit.services import audit_log
from consents.services import patient_has_current_consent
from linking.services import clinician_has_patient
from programs.models import ProgramPrescription
from tracking.models import AdherenceEvent, NRSRecord, ODIAssessment
from tracking.serializers import AdherenceSerializer, NRSRecordSerializer, ODIAssessmentSerializer
from tracking.services import calculate_odi_score


# Create your views here.
class PatientNRSCreateView(APIView):
    permission_classes = [IsPatient]

    def post(self, request):
        if not patient_has_current_consent(request.user.patient_profile):
            return Response({"detail": "Must accept current consent first."}, status=status.HTTP_403_FORBIDDEN)
        serializer = NRSRecordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        record = NRSRecord.objects.create(patient=request.user.patient_profile, value=serializer.validated_data["value"])
        audit_log(AuditEvent.EventType.NRS_RECORDED, request=request, target_ppid=request.user.patient_profile.ppid)
        return Response({"id": record.id, "recorded_at": record.recorded_at}, status=status.HTTP_201_CREATED)
    
class PatientODICreateView(APIView):
    permission_classes = [IsPatient]

    def post(self, request):
        if not patient_has_current_consent(request.user.patient_profile):
            return Response({"detail": "Must accept current consent first."}, status=status.HTTP_403_FORBIDDEN)
        serializer = ODIAssessmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        score = calculate_odi_score(serializer.validated_score["answers"])
        assessment = ODIAssessment.objects.create(patient=request.user.patient_profile, answers=serializer.validated_data["answers"], total_score=score)
        audit_log(AuditEvent.EventType.ODI_RECORDED, request=request, target_ppid=request.user.patient_profile.ppid, metadata={"score": str(score)})
        return Response({"id": assessment.id, "total_score": score, "recorded_at": assessment.recorded_at}, status=status.HTTP_201_CREATED)
    
class PatientAdherenceCreateView(APIView):
    permission_classes = [IsPatient]

    def post(self, request):
        if not patient_has_current_consent(request.user.patient_profile):
            return Response({"detail": "Must accept current consent first."}, status=status.HTTP_403_FORBIDDEN)
        serializer = AdherenceSerializer(data=request.data)
        serializer.is_valid(rasie_exception=True)
        event = AdherenceEvent.objects.create(patient=request.user.patient_profile, session_date=serializer.validated_data["session_date"])
        audit_log(AuditEvent.EventType.ADHERENCE_RECORDED, request=request, target_ppid=request.user.patient_profile.ppid)
        return Response({"id": event.id, "recorded_at": event.recorded_at}, status=status.HTTP_201_CREATED)
    
class ClinicianPatientDashboardView(APIView):
    permission_classes = [IsClinician]

    def get(self, request, ppid: str):
        patient = get_object_or_404(__import__("accounts.models", fromlist=["PatientProfile"]).PatientProfile, ppid=ppid)
        if not clinician_has_patient(request.user, patient):
            audit_log(AuditEvent.EventType.ACCESS_DENIED, request=request, target_ppid=ppid, status=AuditEvent.Status.BLOCKED)
            return Response({"detail":"Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        program = ProgramPrescription.objects.filter(patient=patient, active=True).first()
        audit_log(AuditEvent.EventType.PPID_ACCESSED, request=request, target_ppid=ppid)
        return Response({
            "ppid": ppid,
            "nrs": list(NRSRecord.objects.filter(patient=patient).values("value", "recorded_at")[:20]),
            "odi": list(ODIAssessment.objects.filter(patient=patient).values("total_score", "recorded_at")[:20]),
            "adherence": list(AdherenceEvent.objects.filter(patient=patient).values("session_date", "recorded_at")[:20]),
            "program": None if not program else {
                "title": program.title,
                "exercise_items": program.exercise_items,
                "frequency_per_week": program.frequency_per_week,
                "repetitions": program.repetitions,
                "duration_minutes": program.duration_minutes,
                "progression_notes": program.progression_notes,
                "updated_at": program.updated_at,
            },
        })