from rest_framework import serializers

from .models import LabelReport, ServiceTicket


class ServiceTicketSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)
    relatedEventId = serializers.CharField(source='related_event_id', allow_null=True, required=False)
    createdAt = serializers.DateTimeField(source='created_at', read_only=True)

    class Meta:
        model = ServiceTicket
        fields = ['id', 'title', 'category', 'status', 'relatedEventId', 'assignee', 'note', 'createdAt']


class LabelReportSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)
    eventId = serializers.CharField(source='event_id', allow_null=True, required=False)
    submittedBy = serializers.CharField(source='submitted_by', required=False)
    createdAt = serializers.DateTimeField(source='created_at', read_only=True)

    class Meta:
        model = LabelReport
        fields = ['id', 'eventId', 'label', 'note', 'submittedBy', 'createdAt']
