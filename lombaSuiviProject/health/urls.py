from django.urls import path
from health.views import health_view

urlpatterns = [
    path("health", health_view),
]
