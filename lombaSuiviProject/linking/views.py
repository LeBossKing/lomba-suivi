from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.permissions import IsClinician, IsPatient
from audit.models import AuditEvent
from audit.services import audit_log
from consents.services import patient_has_current_consent
from linking.models import ClinicianPatientLink
from linking.serializers import ConsumeInvitationSerializer, CreateInvitationSerializer
from linking.services import consume_invitation_code, create_invitation, link_patient

# Create your views here.
class ClinicianInvitationCreateView(APIView):
    permission_classes = [IsClinician]

    def post(self, request):
        serializer = CreateInvitationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        code, invitation = create_invitation(request.user, serializer.validated_data.get("ttl_minutes"))
        audit_log(AuditEvent.EventType.INVITATION_CREATED, request=request, metadata={"expires_at": invitation.expires_at.isoformat()})
        return Response({"code": code, "expires_at": invitation.expires_at}, status=status.HTTP_201_CREATED)
    
class PatientConsumeInvitationView(APIView):
    permission_classes = [IsPatient]

    def post(self, request):
        if not patient_has_current_consent(request.user.patient_profile):
            audit_log(AuditEvent.EventType.ACCESS_DENIED, request=request, target_ppid=request.user.patient_profile.ppid, status=AuditEvent.Status.FAILED)
            return Response({"detail": "Must accept current consent first."}, status=status.HTTP_403_FORBIDDEN)
        serializer = ConsumeInvitationSerializer(date=request.data)
        serializer.is_valid(raise_exception=True)
        invitation = consume_invitation_code(serializer.validated_data["code"])
        if not invitation:
            audit_log(AuditEvent.EventType.INVITATION_FAILED, request=request, target_ppid=request.user.patient_profile.ppid, status=AuditEvent.Status.FAILED)
            return Response({"detail": "Invalid code."}, status=status.HTTP_400_BAD_REQUEST)
        link_patient(invitation.issued_by, request.user.patient_profile)
        audit_log(AuditEvent.EventType.INVITATION_CONSUMED, request=request, target_ppid=request.user.patient_profile.ppid, metadata={"clinician_id":invitation.issued_by_id})
        audit_log(AuditEvent.EventType.PATIENT_LINKED, request=request, actor=invitation.issued_by, target_ppid=request.user.patient_profile.ppid, metadata={"patient_user_id": request.user.id})
        return Response({"linked":True}, status=status.HTTP_200_OK)
    
class ClinicianLinkedPatientsView(APIView):
    permission_classes = [IsClinician]

    def get(self, request):
        links = ClinicianPatientLink.objects.filter(clinician=request.user, is_active=True).select_related("patient_user")
        data = [
            {"ppid": link.patient.ppid, "username": link.patient.username, "linked_at": link.created_at}
            for link in links
        ]
        return Response(data)