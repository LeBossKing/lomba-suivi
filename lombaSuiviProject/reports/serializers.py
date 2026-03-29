from rest_framework import serializers
from reports.models import ReportRequest

class ReportRequestSerializer(serializers.Serializer):
    format = serializers.ChoiceField(choices=ReportRequest.Format.choices)