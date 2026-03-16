import hashlib
import os
import secrets
from typing import Iterable
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.utils.crypto import salted_hmac

def generate_ppid() -> str:
    return f""