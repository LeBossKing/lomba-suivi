from celery import shared_task
from alerts.models import AlertRule
from alerts.services import evaluate_patient_rule

@shared_task
def evaluate_alerts_task():
    total = 0
    for rule in AlertRule.objects.filter(active=True).select_related("patient", "clinician"):
        total += len(evaluate_patient_rule(rule))
    return {"created_alerts": total}