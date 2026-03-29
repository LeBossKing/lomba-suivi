from rest_framework import serializers

class ProgramPrescriptionSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=200, required=False, default="LBP Program")
    exercise_items = serializers.ListField(child=serializers.JSONField(), allow_empty=False)
    frequency_per_week = serializers.IntegerField(min_value=1, max_value=14)
    repetitions = serializers.CharField(max_length=100, required=False, allow_blank=True)
    duration_minutes = serializers.IntegerField(min_value=1, max_value=240, required=False, allow_null=True)
    progression_notes = serializers.CharField(required=True, allow_blank=True)