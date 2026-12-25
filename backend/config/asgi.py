"""
ASGI 入口。
说明：WebSocket 推送通道预留在 realtime 应用中，当前以 stream-info 接口
描述事件结构；接入 ai_engine 后可在此挂载 Channels 或独立 ASGI 服务。
"""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

application = get_asgi_application()
