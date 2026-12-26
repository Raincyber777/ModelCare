"""智能音频分析：接收前端采集到的音频特征，调用千问模型判断事件类型。

前端通过浏览器 Web Audio API 采集麦克风的音量/频谱特征（不需要上传原始音频文件），
后端将特征描述构造为 prompt 调用千问，返回判断结果并写入音频事件表。
"""
import json
import logging
import os
from datetime import datetime

import requests
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import AudioEvent, AudioInput

logger = logging.getLogger(__name__)

DASHSCOPE_KEY = os.environ.get('DASHSCOPE_API_KEY', '')
DASHSCOPE_URL = 'https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation'
QWEN_MODEL = 'qwen-plus'

# 千问判断结果到事件类型的映射
TYPE_MAP = {
    'call': 'call',
    'water': 'water',
    'impact': 'impact',
    'none': None,
}

SYSTEM_PROMPT = (
    '你是一个护理院环境声音分析助手。根据输入的音频特征描述，判断是否出现了以下声音事件：\n'
    '- call（呼叫/说话声）：有人在说话、呼叫、求助\n'
    '- water（水声）：倒水、洗漱、淋浴声\n'
    '- impact（碰撞声）：物品掉落、碰撞、关门声\n'
    '- none（无明显事件）：环境安静或只有背景噪音\n\n'
    '只返回 JSON，格式：{"type": "call|water|impact|none", "confidence": 0.0-1.0, "reason": "一句话原因"}'
)


def _call_qwen(feature_desc: str) -> dict:
    """调用千问文本模型，返回判断结果 dict。"""
    if not DASHSCOPE_KEY:
        return {'type': 'none', 'confidence': 0, 'reason': '未配置 DASHSCOPE_API_KEY'}

    body = {
        'model': QWEN_MODEL,
        'input': {
            'messages': [
                {'role': 'system', 'content': SYSTEM_PROMPT},
                {'role': 'user', 'content': feature_desc},
            ]
        },
    }
    headers = {
        'Authorization': f'Bearer {DASHSCOPE_KEY}',
        'Content-Type': 'application/json',
    }
    try:
        resp = requests.post(DASHSCOPE_URL, json=body, headers=headers, timeout=15)
        resp.raise_for_status()
        text = resp.json().get('output', {}).get('text', '')
        # 千问可能返回带 markdown 包裹的 JSON，尝试提取
        text = text.strip()
        if text.startswith('```'):
            text = text.split('```')[1]
            if text.startswith('json'):
                text = text[4:]
        text = text.strip()
        return json.loads(text)
    except Exception as e:
        logger.warning('千问音频分析失败: %s', e)
        return {'type': 'none', 'confidence': 0, 'reason': f'分析失败: {e}'}


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def analyze_audio(request):
    """接收前端采集的音频特征，调千问判断事件类型，写入事件表。

    请求体：
    - volume: 平均音量 (0-1)
    - peak: 峰值音量 (0-1)
    - frequency: 主频特征 (low/mid/high)
    - duration: 录音时长（秒）
    - inputId: 关联的音频输入 ID（可选）
    """
    volume = float(request.data.get('volume', 0))
    peak = float(request.data.get('peak', 0))
    frequency = request.data.get('frequency', 'mid')
    duration = float(request.data.get('duration', 5))
    input_id = request.data.get('inputId')

    # 构造特征描述
    freq_desc = {
        'low': '低频为主（沉闷）',
        'mid': '中频为主（人声范围）',
        'high': '高频为主（清脆）',
    }.get(frequency, '中频')

    feature_desc = (
        f'刚刚录制了 {duration} 秒的环境声音。'
        f'平均音量 {volume:.2f}（0=无声，1=最大声），'
        f'峰值音量 {peak:.2f}，'
        f'声音特征：{freq_desc}。'
        f'请判断是否有护理相关的声音事件。'
    )

    result = _call_qwen(feature_desc)
    event_type_raw = result.get('type', 'none')
    event_type = TYPE_MAP.get(event_type_raw)
    confidence = float(result.get('confidence', 0))
    reason = result.get('reason', '')

    # 如果千问判断无事件，只返回结果不落库
    if event_type is None:
        return Response({
            'detected': False,
            'reason': reason,
            'volume': volume,
            'peak': peak,
        })

    # 找到或创建麦克风输入
    audio_input = None
    if input_id:
        try:
            audio_input = AudioInput.objects.get(id=input_id)
        except AudioInput.DoesNotExist:
            pass
    if not audio_input:
        audio_input, _ = AudioInput.objects.get_or_create(
            name='电脑麦克风',
            defaults={'kind': 'microphone', 'sample_rate': 16000, 'channels': 1, 'status': 'connected'},
        )

    # 写入事件
    event = AudioEvent.objects.create(
        event_type=event_type,
        confidence=confidence,
        occurred_at=timezone.now(),
        input=audio_input,
        status='review',
        origin='live',
    )

    # 音视频融合：窗口内命中配对行为（如水声 × 协助饮水）则关联并提升可信度
    try:
        from apps.core.fusion import link_audio_event
        link_audio_event(event)
    except Exception:
        logger.warning('音视频融合失败', exc_info=True)

    return Response({
        'detected': True,
        'type': event_type,
        'confidence': event.confidence,
        'reason': reason,
        'eventId': str(event.id),
        'linkedRecognitionId': str(event.linked_event_id) if event.linked_event_id else None,
    }, status=status.HTTP_201_CREATED)
