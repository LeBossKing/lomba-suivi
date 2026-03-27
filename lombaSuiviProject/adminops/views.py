from django.shortcuts import render
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.permissions import IsAdminRole
from audit.models import AuditEvent

# Create your views here.
class AuditEventListView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        qs = AuditEvent.objects.all()
        event_type = request.query_params.get("event_type")
        actor_id = request.query_params.get("actor_id")
        if event_type:
            qs = qs.filter(event_type=event_type)
        if actor_id:
            qs = qs.filter(actor_id=actor_id)
        data = list(qs.values("id", "event_type", "status", "target_ppid", "actor_id", "target_user_id", "ip_address", "created_at", "metadata")[:200])
        return Response(data)