from django.db import models


class CacheState(models.Model):
    """边缘节点本地缓存与上行同步状态（单例语义，取最新一条）。"""

    NETWORK_CHOICES = [('online', '在线'), ('degraded', '受限'), ('offline', '离线')]

    network_state = models.CharField(max_length=16, choices=NETWORK_CHOICES, default='offline')
    cached_records = models.PositiveIntegerField(default=0)
    cached_bytes = models.BigIntegerField(default=0)
    capacity_bytes = models.BigIntegerField(default=0)
    pending_upload = models.PositiveIntegerField(default=0)
    uploaded_today = models.PositiveIntegerField(default=0)
    failed_count = models.PositiveIntegerField(default=0)
    last_sync_at = models.DateTimeField(null=True, blank=True)
    auto_resume = models.BooleanField(default=True)
    origin = models.CharField(max_length=8, default='live')
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = '缓存与同步状态'
        ordering = ['-updated_at']

    def __str__(self) -> str:
        return f'cache@{self.updated_at:%Y-%m-%d %H:%M}'


class SyncBatch(models.Model):
    """同步批次：识别记录按批次打包上传，失败进入重试队列。"""

    STATE_CHOICES = [('uploaded', '已上传'), ('pending', '待上传'), ('failed', '失败')]

    batch_id = models.CharField(max_length=32, unique=True)
    record_count = models.PositiveIntegerField(default=0)
    size_bytes = models.BigIntegerField(default=0)
    state = models.CharField(max_length=16, choices=STATE_CHOICES, default='pending')
    attempts = models.PositiveIntegerField(default=0)
    error = models.CharField(max_length=255, blank=True, default='')
    origin = models.CharField(max_length=8, default='live')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = '同步批次'
        ordering = ['-created_at']

    def __str__(self) -> str:
        return self.batch_id
