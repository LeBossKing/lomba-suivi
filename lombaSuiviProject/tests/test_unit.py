from decimal import Decimal
from django.test import TestCase
from accounts.services import create_clinician, register_patient
from alerts.services import upsert_rule, evaluate_patient_rule
from tracking.models import AdherenceEvent, NRSRecord, ODIAssessment
from tracking.services import calculate_odi_score


class ODIScoringTests(TestCase):
    def test_odi_scoring_works(self):
        self.assertEqual(calculate_odi_score([0, 1, 2, 3, 4, 5, 0, 1, 2, 3]), Decimal("42.00"))


class AlertRuleTests(TestCase):
    def test_rule_triggers_expected_alerts(self):
        clinician = create_clinician("clin1", "StrongPass123!!")
        patient_user = register_patient("pat1", "StrongPass123!!")
        patient = patient_user.patient_profile
        NRSRecord.objects.create(patient=patient, value=8)
        ODIAssessment.objects.create(patient=patient, answers=[4]*10, total_score=80)
        AdherenceEvent.objects.create(patient=patient, session_date="2026-03-10")
        rule = upsert_rule(clinician, patient, {"nrs_threshold": 7, "odi_threshold": 40, "adherence_min_pct": "80", "adherence_window_days": 7})
        alerts = evaluate_patient_rule(rule)
        self.assertEqual(len(alerts), 3)
