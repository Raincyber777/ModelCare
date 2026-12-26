"""清除结果类演示数据：python manage.py clear_results

删除识别事件、音频事件、同步批次，并把缓存统计清零。
不影响账号、视频源、行为类别、边缘设备、模型注册等配置数据；
识别/音频事件会在演示过程中由真实模型重新产生。
"""
from django.core.management.base import BaseCommand

from apps.audio.models import AudioEvent
from apps.core.models import CacheState, SyncBatch
from apps.recognition.models import RecognitionEvent


class Command(BaseCommand):
    help = '清除结果类演示数据（识别/音频事件、同步批次、缓存计数），保留账号与配置数据'

    def handle(self, *args, **options):
        events, _ = RecognitionEvent.objects.all().delete()
        audio, _ = AudioEvent.objects.all().delete()
        batches, _ = SyncBatch.objects.all().delete()
        # 缓存统计清零（保留行与容量/网络状态，避免前端拿到空值）
        CacheState.objects.update(
            cached_records=0,
            cached_bytes=0,
            pending_upload=0,
            uploaded_today=0,
            failed_count=0,
            last_sync_at=None,
        )
        self.stdout.write(
            self.style.SUCCESS(
                f'已清除：识别事件 {events} 条、音频事件 {audio} 条、同步批次 {batches} 个；缓存统计已清零。'
            )
        )
