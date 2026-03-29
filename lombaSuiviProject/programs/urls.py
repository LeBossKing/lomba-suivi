from django.urls import path
from programs.views import ClinicianProgramUpsertView, PatientCurrentProgramView

urlpatterns = [
    path("patient/program/current", PatientCurrentProgramView.as_view()),
    path("clinician/patients/<str:ppid>/program", ClinicianProgramUpsertView.as_view()),
]
