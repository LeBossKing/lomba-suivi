from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient
from accounts.services import create_clinician
from consents.models import ConsentDocument

User = get_user_model()


class BaseAPITest(TestCase):
    def setUp(self):
        self.client = APIClient(enforce_csrf_checks=False)
        ConsentDocument.get_current()


class InvitationAndConsentFlowTests(BaseAPITest):
    def test_patient_must_accept_consent_before_linking(self):
        clinician = create_clinician("clinician1", "StrongPass123!!")
        self.client.force_authenticate(user=clinician)
        invitation = self.client.post("/api/clinician/invitations", {}).json()["code"]
        self.client.force_authenticate(user=None)
        signup = self.client.post("/api/auth/signup", {"username": "patx", "password": "StrongPass123!!"}, format="json")
        self.assertEqual(signup.status_code, 201)
        patient = User.objects.get(username="patx")
        self.client.force_authenticate(user=patient)
        res = self.client.post("/api/patient/link", {"code": invitation}, format="json")
        self.assertEqual(res.status_code, 403)
        current = self.client.get("/api/consent/current").json()
        res = self.client.post("/api/consent/accept", {"version": current["version"], "text_hash": current["text_hash"]}, format="json")
        self.assertEqual(res.status_code, 200)
        res = self.client.post("/api/patient/link", {"code": invitation}, format="json")
        self.assertEqual(res.status_code, 200)


class RBACTests(BaseAPITest):
    def test_clinician_cannot_access_unlinked_patient(self):
        clinician = create_clinician("clinician2", "StrongPass123!!")
        self.client.force_authenticate(user=None)
        self.client.post("/api/auth/signup", {"username": "p1", "password": "StrongPass123!!"}, format="json")
        patient = User.objects.get(username="p1")
        self.client.force_authenticate(user=clinician)
        res = self.client.get(f"/api/clinician/patients/{patient.patient_profile.ppid}/dashboard")
        self.assertEqual(res.status_code, 403)