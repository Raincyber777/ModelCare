from rest_framework import serializers

from .models import VideoSource


class VideoSourceSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)
    rtsp = serializers.CharField(source='rtsp_url')
    recognitionEnabled = serializers.BooleanField(source='recognition_enabled', required=False)
    latencyMs = serializers.IntegerField(source='latency_ms', required=False, allow_null=True)
    lastConnectedAt = serializers.DateTimeField(source='last_connected_at', required=False, allow_null=True)

    class Meta:
        model = VideoSource
        fields = [
            'id',
            'name',
            'area',
            'rtsp',
            'resolution',
            'fps',
            'status',
            'recognitionEnabled',
            'latencyMs',
            'lastConnectedAt',
            'note',
            'origin',
        ]

    def validate_rtsp(self, value: str) -> str:
        if not value.startswith('rtsp://'):
            raise serializers.ValidationError('RTSP 地址需以 rtsp:// 开头')
        return value
