from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import VideoSource
from .serializers import VideoSourceSerializer


class VideoSourceViewSet(viewsets.ModelViewSet):
    """视频源 CRUD。测试连接仅回显配置状态，真实 RTSP 握手由 ai_engine.video 执行。"""

    queryset = VideoSource.objects.all()
    serializer_class = VideoSourceSerializer

    @action(detail=True, methods=['post'], url_path='test-connection')
    def test_connection(self, request, pk=None):
        source = self.get_object()
        ok = source.status in ('online', 'degraded')
        return Response(
            {
                'ok': ok,
                'latencyMs': source.latency_ms,
                'message': (
                    'RTSP 参数已读取，连接状态来自节点上报（Django 不执行真实握手）'
                    if ok
                    else '当前视频源未处于在线状态，请检查地址与网络'
                ),
            }
        )

    @action(detail=True, methods=['post'], url_path='refresh-status')
    def refresh_status(self, request, pk=None):
        source = self.get_object()
        source.last_connected_at = timezone.now()
        source.save(update_fields=['last_connected_at'])
        return Response({'ok': True, 'status': source.status})
