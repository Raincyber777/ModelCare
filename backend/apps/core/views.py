import os
from datetime import timedelta

from django.db.models import Count
from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response

from apps.audio.models import AudioEvent
from apps.devices.models import EdgeDevice
from apps.recognition.models import ModelRegistry, RecognitionEvent
from apps.recognition.serializers import RecognitionEventSerializer
from apps.video.models import VideoSource

from .models import CacheState, SyncBatch
from .serializers import CacheStateSerializer, SyncBatchSerializer

INFERENCES_BACKEND = '阿里云百炼 DashScope（qwen3-vl-plus / qwen-plus）'


def _inference_connected() -> bool:
    """推理是否已接入：行为/音频识别均通过 DashScope 云端模型完成，配置了 key 即视为接入。"""
    return bool(os.environ.get('DASHSCOPE_API_KEY'))


@api_view(['GET'])
def health(request):
    """系统健康检查：返回服务与数据库可用性。"""
    db_ok = True
    try:
        VideoSource.objects.exists()
    except Exception:  # pragma: no cover - 仅在数据库不可用时触发
        db_ok = False
    return Response(
        {
            'status': 'ok' if db_ok else 'degraded',
            'service': 'care-process-monitoring',
            'version': '1.0.0',
            'database': 'ok' if db_ok else 'unavailable',
            'inference': 'connected' if _inference_connected() else 'not_connected',
            'time': timezone.now(),
        }
    )


@api_view(['GET'])
def overview(request):
    """工作台总览：聚合设备、任务、识别与音频事件指标。"""
    today = timezone.localtime().replace(hour=0, minute=0, second=0, microsecond=0)
    online = VideoSource.objects.filter(status__in=['online', 'degraded']).count()
    total_sources = VideoSource.objects.count()
    events_today = RecognitionEvent.objects.filter(started_at__gte=today)
    cache = CacheState.objects.first()
    return Response(
        {
            'metrics': {
                'videoOnline': online,
                'videoTotal': total_sources,
                'activeTasks': VideoSource.objects.filter(recognition_enabled=True).count(),
                'todayRecognitions': events_today.count(),
                'todayAudioEvents': AudioEvent.objects.filter(occurred_at__gte=today).count(),
                'pendingReview': RecognitionEvent.objects.filter(status='review').count(),
                'systemState': 'running',
                'uptimeHours': 0,
                'lastEventAt': events_today.order_by('-started_at').values_list('started_at', flat=True).first(),
                'origin': 'live',
            },
            'trend': _hourly_trend(),
            'distribution': _distribution(),
            'recentEvents': RecognitionEventSerializer(
                RecognitionEvent.objects.select_related('category', 'source').order_by('-started_at')[:6],
                many=True,
            ).data,
            'sources': [
                {
                    'id': str(s.id),
                    'name': s.name,
                    'area': s.area,
                    'rtsp': s.rtsp_url,
                    'resolution': s.resolution,
                    'fps': s.fps,
                    'status': s.status,
                    'lastConnectedAt': s.last_connected_at,
                    'recognitionEnabled': s.recognition_enabled,
                    'latencyMs': s.latency_ms,
                    'origin': s.origin,
                    'note': s.note,
                }
                for s in VideoSource.objects.all()
            ],
            'cache': CacheStateSerializer(cache).data if cache else None,
        }
    )


def _hourly_trend():
    now = timezone.localtime()
    buckets = []
    for offset in range(11, -1, -1):
        start = (now - timedelta(hours=offset * 2)).replace(minute=0, second=0, microsecond=0)
        end = start + timedelta(hours=2)
        buckets.append(
            {
                'label': start.strftime('%H'),
                'recognitions': RecognitionEvent.objects.filter(started_at__gte=start, started_at__lt=end).count(),
                'audioEvents': AudioEvent.objects.filter(occurred_at__gte=start, occurred_at__lt=end).count(),
            }
        )
    return buckets


def _distribution():
    rows = (
        RecognitionEvent.objects.values('category__code', 'category__name')
        .annotate(value=Count('id'))
        .order_by('-value')[:8]
    )
    return [{'code': r['category__code'], 'name': r['category__name'], 'value': r['value']} for r in rows]


@api_view(['GET'])
def trend(request):
    """趋势数据：24h 由小时聚合，7d / 30d 由日聚合。"""
    range_key = request.query_params.get('range', '24h')
    now = timezone.localtime()
    points = []
    if range_key == '24h':
        points = _hourly_trend()
    else:
        days = 7 if range_key == '7d' else 30
        for offset in range(days - 1, -1, -1):
            day = (now - timedelta(days=offset)).replace(hour=0, minute=0, second=0, microsecond=0)
            next_day = day + timedelta(days=1)
            points.append(
                {
                    'label': day.strftime('%m-%d'),
                    'recognitions': RecognitionEvent.objects.filter(
                        started_at__gte=day, started_at__lt=next_day
                    ).count(),
                    'audioEvents': AudioEvent.objects.filter(
                        occurred_at__gte=day, occurred_at__lt=next_day
                    ).count(),
                }
            )
    return Response(points)


@api_view(['GET'])
def cache_status(request):
    state = CacheState.objects.first()
    if not state:
        return Response(
            {
                'autoResume': False,
                'networkState': 'offline',
                'cachedRecords': 0,
                'cachedBytes': 0,
                'capacityBytes': 0,
                'pendingUpload': 0,
                'uploadedToday': 0,
                'failedCount': 0,
                'lastSyncAt': None,
                'origin': 'live',
            }
        )
    return Response(CacheStateSerializer(state).data)


@api_view(['GET'])
def cache_batches(request):
    return Response({'count': SyncBatch.objects.count(), 'results': SyncBatchSerializer(SyncBatch.objects.all(), many=True).data})


@api_view(['POST'])
def cache_sync(request):
    """触发同步：将待上传批次标记为已上传（真实实现由边缘节点执行）。"""
    pending = SyncBatch.objects.filter(state='pending')
    uploaded = sum(b.record_count for b in pending)
    pending.update(state='uploaded')
    return Response({'uploaded': uploaded, 'remaining': 0})


@api_view(['POST'])
def cache_retry(request, batch_id: str):
    batch = SyncBatch.objects.filter(batch_id=batch_id).first()
    if not batch:
        return Response({'detail': '批次不存在'}, status=404)
    batch.state = 'uploaded'
    batch.attempts += 1
    batch.error = ''
    batch.save(update_fields=['state', 'attempts', 'error'])
    return Response(SyncBatchSerializer(batch).data)


@api_view(['POST'])
def cache_auto_resume(request):
    value = bool(request.data.get('value', True))
    state = CacheState.objects.first()
    if state:
        state.auto_resume = value
        state.save(update_fields=['auto_resume'])
    return Response({'autoResume': value})


@api_view(['GET'])
def system_info(request):
    """系统能力概览：用于前端顶部状态条与设置页。"""
    connected = _inference_connected()
    return Response(
        {
            'inferenceConnected': connected,
            'inferenceBackend': INFERENCES_BACKEND if connected else '',
            'edgeNodes': EdgeDevice.objects.count(),
            'models': ModelRegistry.objects.count(),
            'realtime': {'protocol': 'websocket', 'status': 'reserved'},
        }
    )
