"""音视频融合推理：同一时间窗口内命中的行为识别与音频事件自动关联并提升可信度。

配对规则（与行为类别配置对应）：
- assist_drinking（协助饮水）↔ water（水声）
- call_response（呼叫响应）  ↔ call（呼叫）
- reposition（体位调整）    ↔ impact（碰撞声）

任一侧事件入库时回看窗口内的对侧事件，命中则双向关联：
双方置信度统一提升为两模型结果的均值 + 关联加成，识别事件备注标注关联来源。
"""
from datetime import timedelta

from django.utils import timezone

from apps.audio.models import AudioEvent
from apps.recognition.models import RecognitionEvent

FUSION_WINDOW_SEC = 60
FUSION_BOOST = 0.05

CATEGORY_AUDIO_PAIRS = {
    'assist_drinking': 'water',
    'call_response': 'call',
    'reposition': 'impact',
}


def _fused_confidence(a: float, b: float) -> float:
    """融合可信度：两模型结果均值 + 关联加成，封顶 0.99。"""
    return min(0.99, round((a + b) / 2 + FUSION_BOOST, 2))


def link_audio_event(audio_event: AudioEvent) -> bool:
    """音频事件入库后，回看窗口内是否有配对类别的识别事件，命中则双向关联。"""
    if audio_event.linked_event_id:
        return False
    pair_codes = [code for code, t in CATEGORY_AUDIO_PAIRS.items() if t == audio_event.event_type]
    if not pair_codes:
        return False  # assist_feeding 等无对应声音的类别不参与融合
    window_start = audio_event.occurred_at - timedelta(seconds=FUSION_WINDOW_SEC)
    recent = (
        RecognitionEvent.objects.filter(
            category__code__in=pair_codes,
            started_at__gte=window_start,
            started_at__lte=audio_event.occurred_at + timedelta(seconds=FUSION_WINDOW_SEC),
        )
        .select_related('category')
        .order_by('-started_at')
        .first()
    )
    if not recent:
        return False
    fused = _fused_confidence(recent.confidence, audio_event.confidence)
    audio_event.linked_event = recent
    audio_event.confidence = fused
    audio_event.save(update_fields=['linked_event', 'confidence'])
    recent.confidence = fused
    recent.note = (f'{recent.note}；' if recent.note else '') + f'音视频关联：{audio_event.get_event_type_display()}'
    recent.save(update_fields=['confidence', 'note'])
    return True


def link_recognition_event(event: RecognitionEvent) -> AudioEvent | None:
    """识别事件入库后，回看窗口内是否有配对类型的未关联音频事件，命中则关联。

    返回被关联的音频事件；无命中或该类别无对应声音时返回 None。
    """
    audio_type = CATEGORY_AUDIO_PAIRS.get(event.category.code)
    if not audio_type:
        return None
    recent = (
        AudioEvent.objects.filter(
            event_type=audio_type,
            linked_event__isnull=True,
            occurred_at__gte=event.started_at - timedelta(seconds=FUSION_WINDOW_SEC),
            occurred_at__lte=event.started_at + timedelta(seconds=FUSION_WINDOW_SEC),
        )
        .select_related('input')
        .order_by('-occurred_at')
        .first()
    )
    if not recent:
        return None
    fused = _fused_confidence(event.confidence, recent.confidence)
    recent.linked_event = event
    recent.confidence = fused
    recent.save(update_fields=['linked_event', 'confidence'])
    event.confidence = fused
    event.note = (f'{event.note}；' if event.note else '') + f'音视频关联：{recent.get_event_type_display()}'
    event.save(update_fields=['confidence', 'note'])
    return recent


def linked_recent_pairs(minutes: int = 60):
    """最近 N 分钟内的已关联音频事件（供状态面板统计）。"""
    since = timezone.now() - timedelta(minutes=minutes)
    return AudioEvent.objects.filter(linked_event__isnull=False, occurred_at__gte=since)
