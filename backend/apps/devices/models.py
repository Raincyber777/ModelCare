import uuid

from django.db import models


class EdgeDevice(models.Model):
    """边缘计算节点。硬件型号与 TOPS 算力必须来自实际配置/上报，默认保持空值。"""

    STATUS_CHOICES = [('online', '在线'), ('offline', '离线'), ('provisioning', '接入配置中')]
    NETWORK_CHOICES = [('wired', '有线'), ('wireless', '无线'), ('disconnected', '未连接')]
    DEPLOY_CHOICES = [('deployed', '已部署'), ('pending', '待部署'), ('none', '未部署')]
    ACCELERATOR_CHOICES = [('GPU', 'GPU'), ('NPU', 'NPU'), ('CPU', 'CPU')]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=64)
    serial = models.CharField(max_length=32, unique=True)
    location = models.CharField(max_length=96, blank=True, default='')
    hardware_model = models.CharField(max_length=64, null=True, blank=True)
    tops = models.FloatField(null=True, blank=True, help_text='AI 算力（TOPS），仅实际配置时填写')
    accelerator = models.CharField(max_length=8, choices=ACCELERATOR_CHOICES, null=True, blank=True)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='provisioning')
    cpu_percent = models.FloatField(null=True, blank=True)
    memory_percent = models.FloatField(null=True, blank=True)
    accelerator_percent = models.FloatField(null=True, blank=True)
    temperature_c = models.FloatField(null=True, blank=True)
    inference_latency_ms = models.FloatField(null=True, blank=True)
    network = models.CharField(max_length=16, choices=NETWORK_CHOICES, default='disconnected')
    model_deploy_state = models.CharField(max_length=16, choices=DEPLOY_CHOICES, default='none')
    deployed_models = models.PositiveSmallIntegerField(default=0)
    last_heartbeat_at = models.DateTimeField(null=True, blank=True, help_text='最近心跳时间，由节点上报')
    origin = models.CharField(max_length=8, default='live')
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = '边缘设备'
        ordering = ['name']

    def __str__(self) -> str:
        return f'{self.name} ({self.serial})'
