from datetime import datetime, timedelta

from django.db.models import Count
from django.db.models.functions import TruncDate
from django.http import HttpResponse
from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response

from apps.recognition.models import RecognitionEvent

HEADERS = ['事件编号', '行为类别', '置信度', '开始时间', '结束时间', '持续时长(秒)', '视频来源', '护理区域', '状态', '模型版本', '数据来源']


def _weekly_summary():
    """近 7 天识别事件按日聚合，用于记录页数据概览。"""
    now = timezone.localtime()
    start = (now - timedelta(days=6)).replace(hour=0, minute=0, second=0, microsecond=0)
    rows = (
        RecognitionEvent.objects.filter(started_at__gte=start)
        .annotate(day=TruncDate('started_at'))
        .values('day')
        .annotate(total=Count('id'))
        .order_by('day')
    )
    mapping = {row['day'].strftime('%Y-%m-%d'): row['total'] for row in rows}
    return [
        {
            'date': (start + timedelta(days=offset)).strftime('%Y-%m-%d'),
            'total': mapping.get((start + timedelta(days=offset)).strftime('%Y-%m-%d'), 0),
        }
        for offset in range(7)
    ]


@api_view(['GET'])
def records_summary(request):
    status_rows = RecognitionEvent.objects.values('status').annotate(total=Count('id'))
    return Response(
        {
            'total': RecognitionEvent.objects.count(),
            'byStatus': {row['status']: row['total'] for row in status_rows},
            'weekly': _weekly_summary(),
        }
    )


@api_view(['GET'])
def records_export(request):
    """导出筛选结果为 CSV（带 BOM，兼容 Excel 中文）。"""
    qs = RecognitionEvent.objects.select_related('category', 'source').order_by('-started_at')
    if request.query_params.get('from'):
        qs = qs.filter(started_at__gte=request.query_params['from'])
    if request.query_params.get('to'):
        qs = qs.filter(started_at__lte=request.query_params['to'])
    if request.query_params.get('categoryCode'):
        qs = qs.filter(category__code=request.query_params['categoryCode'])

    lines = [','.join(f'"{h}"' for h in HEADERS)]
    for event in qs[:5000]:
        row = [
            str(event.id),
            event.category.name,
            f'{event.confidence * 100:.0f}%',
            timezone.localtime(event.started_at).strftime('%Y-%m-%d %H:%M:%S'),
            timezone.localtime(event.ended_at).strftime('%Y-%m-%d %H:%M:%S') if event.ended_at else '进行中',
            str(event.duration_sec or ''),
            event.source.name if event.source else '—',
            event.source.area if event.source else '—',
            event.get_status_display(),
            event.model_version,
            '演示数据' if event.origin == 'demo' else '真实数据',
        ]
        lines.append(','.join(f'"{cell}"' for cell in row))

    filename = f'care-records-{datetime.now():%Y%m%d%H%M}.csv'
    response = HttpResponse('\uFEFF' + '\r\n'.join(lines), content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response
