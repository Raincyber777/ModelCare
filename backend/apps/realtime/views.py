from django.conf import settings
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .protocol import EVENT_SCHEMA


@api_view(['GET'])
def stream_info(request):
    """实时推送通道描述（预留）。

    当前未启用 WebSocket 服务端实现，前端使用 Mock 事件流；
    接入 ai_engine 后由独立 ASGI 进程 / Channels 提供该通道。
    """
    return Response(
        {
            'protocol': 'websocket',
            'path': settings.REALTIME_WS_PATH,
            'status': 'reserved',
            'implemented': False,
            'channels': EVENT_SCHEMA,
            'note': '当前版本不建立真实 WebSocket 连接，事件结构已固定，便于前端与边缘节点对接。',
        }
    )
