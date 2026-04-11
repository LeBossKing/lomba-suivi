from django.db import models
import os
from common.utils import hash_text

# Create your models here.
class ConsentDocument(models.Model):
    version = models.CharField(max_length=32, unique=True)
    text = models.TextField()
    text_hash = models.CharField(max_length=64)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @classmethod
    def get_current(cls):
        version = os.getenv("CONSENT_VERSION", "1.0")
        text = os.getenv("CONSENT_TEXT", "J'accepte le suivi LBP pseudonymisé.")
        obj, _ = cls.objects.get_or_create(
            version=version,
            defaults={"text":text, "text_hash":hash_text(text), "is_active":True},
        )
        cls.objects.exclude(id=obj.id).update(is_active=False)
        return obj

class ConsentRecord(models.Model):
    patient = models.ForeignKey("accounts.PatientProfile", on_delete=models.CASCADE, related_name="consents")
    consent_version = models.CharField(max_length=32)
    consent_text_hash = models.CharField(max_length=64)
    accepted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-accepted_at"] 
