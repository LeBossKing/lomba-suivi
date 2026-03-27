from django.urls import path
from .views import AdminClinicianDetailView, AdminClinicianListCreateView, LoginView, LogoutView, MePPIDView, SignupView

urlpatterns = [
    path("auth/signup", SignupView.as_view()),
    path("auth/login", LoginView.as_view()),
    path("auth/logout", LogoutView.as_view()),
    path("me/ppid", MePPIDView.as_view()),
    path("admin/clinicians", AdminClinicianListCreateView.as_view()),
    path("admin/clinicians/<int:user_id>", AdminClinicianDetailView.as_view()),
]
