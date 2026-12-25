import uuid

from django.db import models


class VideoSource(models.Model):
    """视频源：RTSP 接入配置与连接状态（状态由边缘节点上报）。"""

    STATUS_CHOICES = [
        ('online', '在线'),
        ('degraded', '信号劣化'),
        ('connecting', '连接中'),
        ('offline', '离线'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=64)
    area = models.CharField(max_length=64)
    rtsp_url = models.CharField(max_length=500, help_text='RTSP 拉流地址，含凭据')
    resolution = models.CharField(max_length=16, default='1280×720')
    fps = models.PositiveSmallIntegerField(default=0)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='offline')
    recognition_enabled = models.BooleanField(default=True)
    latency_ms = models.PositiveIntegerField(null=True, blank=True)
    last_connected_at = models.DateTimeField(null=True, blank=True)
    note = models.CharField(max_length=255, blank=True, default='')
    origin = models.CharField(max_length=8, default='live', help_text='demo / live')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = '视频源'
        ordering = ['area', 'name']

    def __str__(self) -> str:
        return f'{self.name} ({self.area})'
