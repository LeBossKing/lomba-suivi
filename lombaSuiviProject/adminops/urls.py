from django.urls import path
from adminops.views import AuditEventListView

urlpatterns = [
    path("admin/audit-events", AuditEventListView.as_view()),
]
