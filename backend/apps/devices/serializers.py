from rest_framework import serializers

from .models import EdgeDevice


class EdgeDeviceSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)
    hardwareModel = serializers.CharField(source='hardware_model', allow_null=True, required=False)
    cpuPercent = serializers.FloatField(source='cpu_percent', allow_null=True, required=False)
    memoryPercent = serializers.FloatField(source='memory_percent', allow_null=True, required=False)
    acceleratorPercent = serializers.FloatField(source='accelerator_percent', allow_null=True, required=False)
    temperatureC = serializers.FloatField(source='temperature_c', allow_null=True, required=False)
    inferenceLatencyMs = serializers.FloatField(source='inference_latency_ms', allow_null=True, required=False)
    modelDeployState = serializers.CharField(source='model_deploy_state', required=False)
    deployedModels = serializers.IntegerField(source='deployed_models', required=False)
    lastHeartbeatAt = serializers.DateTimeField(source='last_heartbeat_at', allow_null=True, required=False)

    class Meta:
        model = EdgeDevice
        fields = [
            'id',
            'name',
            'serial',
            'location',
            'hardwareModel',
            'tops',
            'accelerator',
            'status',
            'cpuPercent',
            'memoryPercent',
            'acceleratorPercent',
            'temperatureC',
            'inferenceLatencyMs',
            'network',
            'modelDeployState',
            'deployedModels',
            'lastHeartbeatAt',
            'origin',
        ]
