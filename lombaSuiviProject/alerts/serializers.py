from rest_framework import serializers

class AlertRuleSerializer(serializers.Serializer):
    nrs_threshold = serializers.IntegerField(required=False, allow_null=True, min_value=0, max_value=10)
    odi_threshold = serializers.IntegerField(required=False, allow_null=True, min_value=0, max_value=100)
    adherence_min_pct = serializers.DecimalField(required=False, allow_null=True, max_digits=5, decimal_places=2)
    adherence_window_days = serializers.IntegerField(required=False, min_value=1, max_value=30)
    active = serializers.BooleanField(required=False)