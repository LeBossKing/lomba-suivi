from django.urls import path
from .views import ReportDownloadView, ReportRequestCreateView, ReportRequestDetailView

urlpatterns = [
    path("patients/<str:ppid>/report-requests", ReportRequestCreateView.as_view()),
    path("reports/<int:report_id>", ReportRequestDetailView.as_view()),
    path("reports/<int:report_id>/download", ReportDownloadView.as_view()),
]
