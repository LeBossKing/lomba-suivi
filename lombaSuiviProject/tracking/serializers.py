from rest_framework import serializers
from common.utils import ensure_score_range

class NRSRecordSerializer(serializers.Serializer):
    value = serializers.IntegerField(min_value=0, max_value=10)

class ODIAssessmentSerializer(serializers.Serializer):
    answers = serializers.ListField(child=serializers.IntegerField(), min_length=10, max_length=10)

    def validate_answers(self, value):
        ensure_score_range(value, 0, 5)
        return value

class AdherenceSerializer(serializers.Serializer):
    session_date = serializers.DateField()