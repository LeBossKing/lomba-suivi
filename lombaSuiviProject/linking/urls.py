from django.urls import path
from linking.views import ClinicianInvitationCreateView, ClinicianLinkedPatientsView, PatientConsumeInvitationView

urlpatterns = [
    path("clinician/invitations", ClinicianInvitationCreateView.as_view()),
    path("patient/link", PatientConsumeInvitationView.as_view()),
    path("clinician/patients", ClinicianLinkedPatientsView.as_view()),
]