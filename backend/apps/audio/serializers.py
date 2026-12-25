from rest_framework import serializers

from .models import AudioEvent, AudioInput


class AudioInputSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)
    sampleRate = serializers.IntegerField(source='sample_rate', allow_null=True, required=False)

    class Meta:
        model = AudioInput
        fields = ['id', 'name', 'kind', 'sampleRate', 'channels', 'status', 'origin']


class AudioEventSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)
    type = serializers.CharField(source='event_type')
    occurredAt = serializers.DateTimeField(source='occurred_at')
    inputId = serializers.CharField(source='input_id', allow_null=True, read_only=True)
    linkedRecognitionId = serializers.SerializerMethodField()

    class Meta:
        model = AudioEvent
        fields = ['id', 'type', 'confidence', 'occurredAt', 'inputId', 'linkedRecognitionId', 'status', 'origin']

    def get_linkedRecognitionId(self, obj: AudioEvent):
        return str(obj.linked_event_id) if obj.linked_event_id else None
