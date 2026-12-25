import uuid

from django.db import models


class ServiceTicket(models.Model):
    """服务工单：由识别事件衍生的照护任务/工单，供后续闭环处理。"""

    STATUS_CHOICES = [
        ('open', '待处理'),
        ('processing', '处理中'),
        ('closed', '已完成'),
        ('cancelled', '已取消'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=96)
    category = models.CharField(max_length=32, blank=True, default='')
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='open')
    related_event = models.ForeignKey(
        'recognition.RecognitionEvent', null=True, blank=True, on_delete=models.SET_NULL, related_name='tickets'
    )
    assignee = models.CharField(max_length=32, blank=True, default='')
    note = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = '服务工单'
        ordering = ['-created_at']

    def __str__(self) -> str:
        return self.title


class LabelReport(models.Model):
    """标签上报：护理人员对识别结果的纠错与补充标注，用于后续模型迭代。"""

    LABEL_CHOICES = [
        ('correct', '识别正确'),
        ('wrong_category', '类别错误'),
        ('false_positive', '误报'),
        ('missed', '漏报'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    event = models.ForeignKey(
        'recognition.RecognitionEvent', null=True, blank=True, on_delete=models.SET_NULL, related_name='labels'
    )
    label = models.CharField(max_length=24, choices=LABEL_CHOICES)
    note = models.TextField(blank=True, default='')
    submitted_by = models.CharField(max_length=32, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = '标签上报'
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f'{self.get_label_display()} @ {self.created_at:%m-%d %H:%M}'
