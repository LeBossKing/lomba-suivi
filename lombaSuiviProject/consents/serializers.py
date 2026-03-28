from rest_framework import serializers

class ConsentAcceptSerializer(serializers.Serializer):
    version = serializers.CharField(max_length=12)
    text_hash = serializers.CharField(max_length=64)