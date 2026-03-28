import os
from .models import AlertEvent, AlertRule
from audit.models import AuditEvent
from audit.services import audit_log
from programs.models import ProgramPrescription
from tracking.models import NRSRecord, ODIAssessment
from tracking.services import adherence_percentage

def default_rule_values():
    return {
        "nrs_threshold": int(os.getenv("ALERT_NRS_THRESHOLD", "7")),
        "odi_threshold": int(os.getenv("ALERT_ODI_THRESHOLD", "40")),
        "adherence_min_pct": os.getenv("ALERT_ADHERENCE_MIN_PCT", "50"),
        "adherence_window_days": int(os.getenv("ALERT_ADHERENCE_WINDOW_DAYS", "7")),
        "active": True
    }

def upsert_rule(clinician, patient, data):
    defaults = default_rule_values()
    defaults.update(data)
    rule, _ = AlertRule.objects.update_or_create(clinician=clinician, patient=patient, defaults=defaults)
    return rule

def evaluate_patient_rule(rule: AlertRule):
    if not rule.active:
        return []
    created = []
    last_nrs = NRSRecord.objects.filter(patient=rule.patient).first()
    if last_nrs and rule.nrs_threshold is not None and last_nrs.value >= rule.nrs_threshold:
        created.append(AlertEvent.objects.create(patient=rule.patient, clinician=rule.clinician, rule=rule, reason="NRS_THRESHOLD", details={"value": last_nrs.value, "threshold":rule.nrs_threshold}))
    last_odi = ODIAssessment.objects.filter(patient=rule.patient).first()
    if last_odi and rule.odi_threshold is not None and float(last_odi.total_score) >= rule.odi_threshold:
        created.append(AlertEvent.objects.create(patient=rule.patient, clinician=rule.clinician, rule=rule, reason="ODI_THRESHOLD", details={"value": str(last_odi.total_score), "threshold": rule.odi_threshold}))
    current_program = ProgramPrescription.objects.filter(patient=rule.patient, active=True).first()
    target = current_program.frequency_per_week if current_program else 3
    adherence_pct = adherence_percentage(rule.patient, rule.adherence_window_days, target)
    if rule.adherence_min_pct is not None and adherence_pct < rule.adherence_min_pct:
        created.append(AlertEvent.objects.create(patient=rule.patient, clinician=rule.clinician, rule=rule, reason="ADHERENCE_LOW", details={"value": str(adherence_pct), "threshold": str(rule.adherence_min_pct), "window_days": rule.adherence_window_days}))
    for alert in created:
        audit_log(AuditEvent.EventType.ALERT_TRIGGERED, actor=None, target_ppid=rule.patient.ppid, metadata={"alert_id": alert.id, "reason": alert.reason})
    return created