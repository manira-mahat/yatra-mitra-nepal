from rest_framework import serializers

from .models import JoinRequest, TripMember


class JoinRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = JoinRequest
        fields = ['id', 'travel_plan', 'requester', 'status', 'message', 'created_at', 'updated_at']
        read_only_fields = ['id', 'requester', 'status', 'created_at', 'updated_at']
