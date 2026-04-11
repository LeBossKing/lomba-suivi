from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.permissions import IsPatient
from audit.models import AuditEvent
from audit.services import audit_log
from consents.models import ConsentDocument, ConsentRecord
from consents.serializers import ConsentAcceptSerializer

# Create your views here.
class CurrentConsentView(APIView):
    permission_classes = [IsPatient]

    def get(self, request):
        current = ConsentDocument.get_current()
        return Response({"version": current.version, "text": current.text, "text_hash": current.text_hash})
    
class AcceptConsentView(APIView):
    permission_classes = [IsPatient]

    def post(self, request):
        current = ConsentDocument.get_current()
        serializer = ConsentAcceptSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if serializer.validated_data["version"] != current.version or serializer.validated_data["text_hash"] != current.text_hash:
            audit_log(AuditEvent.EventType.CONSENT_REJECTED, request=request, target_ppid=request.user.patient_profile.ppid, status=AuditEvent.Status.FAILED)
            return Response({"detail": "Consent version changed."}, status=status.HTTP_409_CONFLICT)
        ConsentRecord.objects.create(
            patient=request.user.patient_profile,
            consent_version=current.version,
            consent_text_hash=current.text_hash, 
        ) 
        audit_log(AuditEvent.EventType.CONSENT_ACCEPTED, request=request, target_ppid=request.user.patient_profile.ppid, metadata={"version": current.version})
        return Response({"version": current.version}, status=status.HTTP_200_OK)
