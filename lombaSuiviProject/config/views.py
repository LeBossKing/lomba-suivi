from django.shortcuts import render

# Create your views here.
def patient_dashboard(request):
    return render(request, "patient_dashboard.html", {
        "patient": request.user.patient_profile,
        "nrs_records": [],
    })