from consents.models import ConsentDocument, ConsentRecord

def patient_has_current_consent(patient_profile) -> bool:
    current = ConsentDocument.get_current()
    return ConsentRecord.objects.filter(
        patient = patient_profile,
        consent_version = current.version,
        consent_text_hash = current.text_hash,
    ).exists()