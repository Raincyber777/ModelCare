import uuid

from django.db import models


class AudioInput(models.Model):
    """音频采集输入。未接入时 status=unconfigured，系统不会伪造在线状态。"""

    STATUS_CHOICES = [('unconfigured', '未接入'), ('connected', '已连接')]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=64)
    kind = models.CharField(max_length=64, blank=True, default='')
    sample_rate = models.PositiveIntegerField(null=True, blank=True)
    channels = models.PositiveSmallIntegerField(null=True, blank=True)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='unconfigured')
    origin = models.CharField(max_length=8, default='live')
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = '音频输入'
        ordering = ['name']

    def __str__(self) -> str:
        return self.name


class AudioEvent(models.Model):
    """环境声音事件。类别仅确认「呼叫 / 水声 / 碰撞声」三类。"""

    TYPE_CHOICES = [('call', '呼叫'), ('water', '水声'), ('impact', '碰撞声')]
    STATUS_CHOICES = [('confirmed', '已确认'), ('review', '待复核')]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    event_type = models.CharField(max_length=16, choices=TYPE_CHOICES)
    confidence = models.FloatField(default=0)
    occurred_at = models.DateTimeField()
    input = models.ForeignKey(AudioInput, null=True, blank=True, on_delete=models.SET_NULL, related_name='events')
    linked_event = models.ForeignKey(
        'recognition.RecognitionEvent',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='audio_events',
    )
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='review')
    origin = models.CharField(max_length=8, default='live')

    class Meta:
        verbose_name = '音频事件'
        ordering = ['-occurred_at']

    def __str__(self) -> str:
        return f'{self.get_event_type_display()} @ {self.occurred_at:%H:%M:%S}'
