from django.urls import path
from alerts.views import AlertListView, AlertRuleUpsertView

urlpatterns = [
    path("clinician/patients/<str:ppid>/alert-rules", AlertRuleUpsertView.as_view()),
    path("clinician/patients/<str:ppid>/alerts", AlertListView.as_view()),
]
