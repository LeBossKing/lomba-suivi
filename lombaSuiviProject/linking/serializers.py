from rest_framework import serializers

class ConsumeInvitationSerializer(serializers.Serializer):
    code = serializers.CharField(max_length=32)

class CreateInvitationSerializer(serializers.Serializer):
    ttl_minutes = serializers.IntegerField(required=False, min_value=5, max_value=1440)