import os
from django.utils import timezone
from common.utils import generate_invitation_code, hash_invitation_code
from linking.models import ClinicianPatientLink, InvitationCode

def create_invitation(clinician, ttl_minutes: int | None = None):
    ttl = ttl_minutes or int(os.getenv("DEFAULT_INVITATION_TTL_MINUTES", "30"))
    code = generate_invitation_code()
    invitation = InvitationCode.objects.create(
        code_hash=hash_invitation_code(code),
        issued_by=clinician,
        expires_at=timezone.now() + timezone.timedelta(minutes=ttl)
    )
    return code, invitation

def consume_invitation_code(code: str):
    try:
        invitation = InvitationCode.objects.get(code_hash=hash_invitation_code(code))
    except InvitationCode.DoesNotExist:
        return None
    if not invitation.is_usable():
        if invitation.status == InvitationCode.Status.ACTIVE and invitation.expires_at <=timezone.now():
            invitation.status = InvitationCode.Status.EXPIRED
            invitation.save(update_fields=["status"])
        return None
    invitation.status = InvitationCode.Status.CONSUMED
    invitation.consumed_at = timezone.now()
    invitation.save(update_fields=["status", "consumed_at"])
    return invitation

def link_patient(clinician, patient_profile):
    link, _ = ClinicianPatientLink.objects.get_or_create(clinician=clinician, patient=patient_profile, defaults={"is_active":True})
    if not link.is_active:
        link.is_active = True
        link.save(update_fields=["is_active"])
    return link

def clinician_has_patient(clinician, patient_profile) -> bool:
    return ClinicianPatientLink.objects.filter(clinician=clinician, patient=patient_profile, is_active=True).exists()