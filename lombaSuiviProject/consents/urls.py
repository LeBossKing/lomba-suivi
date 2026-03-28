from django.urls import path
from consents.views import AcceptConsentView, CurrentConsentView

urlpatterns = [
    path("consent/current", CurrentConsentView.as_view()),
    path("consent/accept", AcceptConsentView.as_view()),
]
