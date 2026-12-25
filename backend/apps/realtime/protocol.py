"""
实时事件协议（预留）
------------------------------------------------------------------
真实实现由 ai_engine 在边缘节点产生事件，通过 WebSocket 推送：
    /ws/v1/events/

事件统一信封：
{
  "eventId": "uuid",
  "channel": "recognition.event" | "audio.event" | "device.status" | "sync.status",
  "occurredAt": "ISO-8601",
  "origin": "live" | "demo",
  "payload": { ... }
}

Django 侧仅提供 stream-info 描述与 HTTP 接收接口，不在请求周期内执行
视频解码或模型推理，避免阻塞 Web 进程。
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Literal

Channel = Literal['recognition.event', 'audio.event', 'device.status', 'sync.status']


@dataclass
class EventEnvelope:
    eventId: str
    channel: Channel
    occurredAt: datetime
    origin: Literal['live', 'demo']
    payload: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            'eventId': self.eventId,
            'channel': self.channel,
            'occurredAt': self.occurredAt.isoformat(),
            'origin': self.origin,
            'payload': self.payload,
        }


EVENT_SCHEMA = {
    'recognition.event': {
        'description': '新的识别事件（可由 ai_engine 推送到前端实时事件栏）',
        'payload': {
            'id': 'string',
            'categoryCode': 'string',
            'categoryName': 'string',
            'confidence': 'number(0-1)',
            'startedAt': 'ISO-8601',
            'endedAt': 'ISO-8601 | null',
            'sourceId': 'string',
            'sourceName': 'string',
            'area': 'string',
            'audioEventIds': 'string[]',
            'status': 'confirmed | review | invalid | processing',
            'modelVersion': 'string',
            'origin': 'live | demo',
        },
    },
    'audio.event': {
        'description': '环境声音事件',
        'payload': {
            'id': 'string',
            'type': 'call | water | impact',
            'confidence': 'number(0-1)',
            'occurredAt': 'ISO-8601',
            'linkedRecognitionId': 'string | null',
        },
    },
    'device.status': {
        'description': '视频源或边缘节点状态变化',
        'payload': {'deviceType': 'video | edge', 'id': 'string', 'status': 'string', 'latencyMs': 'number | null'},
    },
    'sync.status': {
        'description': '缓存与同步进度',
        'payload': {'pendingUpload': 'number', 'uploadedToday': 'number', 'lastSyncAt': 'ISO-8601 | null'},
    },
}
