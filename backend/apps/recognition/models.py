import uuid

from django.db import models


class BehaviorCategory(models.Model):
    """护理行为类别。系统预留 12 个槽位，未确认的类别保持 unconfigured。"""

    STATE_CHOICES = [('configured', '已配置'), ('unconfigured', '待配置')]

    code = models.CharField(max_length=32, unique=True)
    index = models.PositiveSmallIntegerField(unique=True)
    name = models.CharField(max_length=32)
    state = models.CharField(max_length=16, choices=STATE_CHOICES, default='unconfigured')
    description = models.TextField(blank=True, default='')
    origin = models.CharField(max_length=8, default='live')

    class Meta:
        verbose_name = '护理行为类别'
        ordering = ['index']

    def __str__(self) -> str:
        return f'{self.index:02d} {self.name}'


class RecognitionEvent(models.Model):
    """识别事件：由边缘节点推理产生并上报，Django 仅做结构化存储。"""

    STATUS_CHOICES = [
        ('confirmed', '已确认'),
        ('review', '待复核'),
        ('invalid', '已排除'),
        ('processing', '识别中'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    category = models.ForeignKey(BehaviorCategory, on_delete=models.PROTECT, related_name='events')
    confidence = models.FloatField(default=0)
    started_at = models.DateTimeField()
    ended_at = models.DateTimeField(null=True, blank=True)
    duration_sec = models.PositiveIntegerField(null=True, blank=True)
    source = models.ForeignKey(
        'video.VideoSource', null=True, blank=True, on_delete=models.SET_NULL, related_name='events'
    )
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='review')
    model_version = models.CharField(max_length=64, blank=True, default='')
    note = models.CharField(max_length=255, blank=True, default='')
    origin = models.CharField(max_length=8, default='live', help_text='demo / live')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = '识别事件'
        ordering = ['-started_at']
        indexes = [
            models.Index(fields=['started_at']),
            models.Index(fields=['status']),
        ]

    def __str__(self) -> str:
        return f'{self.category.name} @ {self.started_at:%m-%d %H:%M}'


class ModelRegistry(models.Model):
    """模型登记：只维护元信息与加载状态，不在 Django 内执行推理。"""

    KIND_CHOICES = [('video', '视频'), ('audio', '音频')]
    FILE_STATE_CHOICES = [('verified', '已校验'), ('missing', '文件缺失')]
    LOAD_STATE_CHOICES = [('loaded', '已加载'), ('unloaded', '未加载'), ('failed', '加载失败')]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    kind = models.CharField(max_length=8, choices=KIND_CHOICES)
    name = models.CharField(max_length=64)
    version = models.CharField(max_length=32)
    format = models.CharField(max_length=16, default='ONNX')
    file_state = models.CharField(max_length=16, choices=FILE_STATE_CHOICES, default='verified')
    load_state = models.CharField(max_length=16, choices=LOAD_STATE_CHOICES, default='unloaded')
    runtime = models.CharField(max_length=32, null=True, blank=True)
    size_mb = models.FloatField(null=True, blank=True)
    enabled = models.BooleanField(default=False)
    description = models.TextField(blank=True, default='')
    origin = models.CharField(max_length=8, default='live')
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = '模型登记'
        ordering = ['kind', 'name']

    def __str__(self) -> str:
        return f'{self.name} {self.version}'
