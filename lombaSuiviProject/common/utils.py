import hashlib
import os
import secrets
from typing import Iterable
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.utils.crypto import salted_hmac

def generate_ppid() -> str:
    return f"PPID-{secrets.token_hex(8).upper()}"

def hash_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()

def generate_invitation_code() -> str:
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    return "".join(secrets.choice(alphabet) for _ in range(12))

def hash_invitation_code(code: str) -> str:
    return salted_hmac("invitation-code", code, secret=settings.SECRET_KEY).hexdigest()

def ensure_score_range(values: Iterable[int], min_value: int, max_value: int) -> None:
    for value in values:
        if value < min_value or value > max_value:
            raise ValidationError(f"Each value must be between {min_value} and {min_value}.")

def env_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except:
        return default
    
def now_plus_minutes(minutes: int):
    return timezone.now() + timezone.timedelta(minutes=minutes)