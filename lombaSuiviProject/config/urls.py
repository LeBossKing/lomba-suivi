from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/django/", admin.site.urls),
    path("api/", include("accounts.urls")),
    path("api/", include("consents.urls")),
    path("api/", include("linking.urls")),
    path("api/", include("programs.urls")),
    path("api/", include("tracking.urls")),
    path("api/", include("alerts.urls")),
    path("api/", include("reports.urls")),
    path("api/", include("adminops.urls")),
    path("", include("health.urls")),
]
