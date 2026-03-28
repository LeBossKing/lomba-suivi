from decimal import Decimal, ROUND_HALF_UP
from django.db.models import Count
from django.utils import timezone
from consents.services import patient_has_current_consent
from tracking.models import AdherenceEvent

def calculate_odi_score(answers: list[int]) -> Decimal:
    total = sum(answers)
    score = (Decimal(total) / Decimal(50)) * Decimal(100)
    return score.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def adherence_percentage(patient, window_days: int = 7, target_sessions_per_week: int = 3) -> Decimal:
    start = timezone.now().date() - timezone.timedelta(days=window_days)
    completed = AdherenceEvent.objects.filter(patient=patient, session_date__gte=start).aggregate(total=count("id"))["total"] or 0
    expected = max(1, round((target_sessions_per_week / 7) * window_days))
    return (Decimal(completed) / Decimal(expected) * Decimal(100)).quantize(Decimal("0.01"))

def require_current_consent(patient_profile) -> bool:
    return patient_has_current_consent(patient_profile)