from rest_framework import serializers

from .models import Report


class ReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Report
        fields = [
            'id', 'reporter', 'report_type', 'object_id',
            'reason', 'status', 'created_at',
        ]
        read_only_fields = ['id', 'reporter', 'status', 'created_at']
