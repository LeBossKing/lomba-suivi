from django.test import TestCase, override_settings
from rest_framework.test import APIClient
from accounts.models import LoginLockout
from accounts.services import register_patient


class LockoutTests(TestCase):
    def test_lockout_after_repeated_failed_logins(self):
        client = APIClient(enforce_csrf_checks=False)
        register_patient("securepat", "StrongPass123!!")
        for _ in range(10):
            client.post("/api/auth/login", {"username": "securepat", "password": "badpass"}, format="json")
        record = LoginLockout.objects.get(username="securepat")
        self.assertTrue(record.is_locked())
