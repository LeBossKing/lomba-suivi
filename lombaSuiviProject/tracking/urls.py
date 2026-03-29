from django.urls import path
from .views import ClinicianPatientDashboardView, PatientAdherenceCreateView, PatientNRSCreateView, PatientODICreateView

urlpatterns = [
    path("self-tracking/nrs", PatientNRSCreateView.as_view()),
    path("self-tracking/odi", PatientODICreateView.as_view()),
    path("self-tracking/adherence", PatientAdherenceCreateView.as_view()),
    path("clinician/patients/<str:ppid>/dashboard", ClinicianPatientDashboardView.as_view()),
]
