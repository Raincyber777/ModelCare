"""演示视频分析：接收前端从监控画面抽取的帧，调用千问视觉模型识别护理行为。

前端上传本地视频循环播放当作监控画面，定时用 canvas 抽帧（JPEG base64），
后端将帧 + 数据库中已配置的行为类别构造为 prompt 调用千问视觉模型（qwen3-vl-plus），
返回判断结果并写入识别事件表。同一通道同一行为的连续识别会合并延长事件时长。
"""
import json
import logging
import os
from datetime import timedelta

import requests
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.recognition.models import BehaviorCategory, RecognitionEvent
from apps.recognition.serializers import RecognitionEventSerializer
from .models import VideoSource

logger = logging.getLogger(__name__)

DASHSCOPE_KEY = os.environ.get('DASHSCOPE_API_KEY', '')
# qwen-vl-plus 已退役（请求报 Model not exist），key 下现役视觉模型为 qwen3-vl-plus；
# 走 OpenAI 兼容端点，请求/响应均为 OpenAI chat 格式。
DASHSCOPE_VL_URL = 'https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions'
QWEN_VL_MODEL = 'qwen3-vl-plus'

# 合并窗口：同一通道同一行为在该窗口内重复识别时延长原事件，不新建
MERGE_WINDOW_SEC = 120


def _build_prompt(categories) -> str:
    lines = ['你是护理院监控画面的行为分析助手。请判断画面中老人正在进行的行为，从以下类别中选择最匹配的一个：']
    for c in categories:
        desc = f'（{c.description}）' if c.description else ''
        lines.append(f'- {c.code}（{c.name}）{desc}')
    lines.append(
        '- none（无事件）：画面中看不到老人，或无法判断上述任何行为\n\n'
        '只返回 JSON，格式：{"category": "类别代码|none", "confidence": 0.0-1.0, "reason": "一句话原因"}'
    )
    return '\n'.join(lines)


def _call_qwen_vl(frame_b64: str, prompt: str) -> dict:
    """调用千问视觉模型，返回判断结果 dict。"""
    if not DASHSCOPE_KEY:
        return {'category': 'none', 'confidence': 0, 'reason': '未配置 DASHSCOPE_API_KEY'}

    body = {
        'model': QWEN_VL_MODEL,
        'messages': [
            {
                'role': 'user',
                'content': [
                    {'type': 'image_url', 'image_url': {'url': f'data:image/jpeg;base64,{frame_b64}'}},
                    {'type': 'text', 'text': prompt},
                ],
            }
        ],
    }
    headers = {
        'Authorization': f'Bearer {DASHSCOPE_KEY}',
        'Content-Type': 'application/json',
    }
    try:
        resp = requests.post(DASHSCOPE_VL_URL, json=body, headers=headers, timeout=25)
        resp.raise_for_status()
        content = resp.json().get('choices', [{}])[0].get('message', {}).get('content', '')
        # content 可能是字符串或 [{text: ...}] 数组，统一取文本
        if isinstance(content, list):
            content = ''.join(part.get('text', '') for part in content)
        text = str(content).strip()
        # qwen3 系模型可能带思考标签，剥掉后再解析
        if '<think>' in text:
            text = text.split('</think>')[-1]
        # 模型可能返回带 markdown 包裹的 JSON，尝试提取
        if text.startswith('```'):
            text = text.split('```')[1]
            if text.startswith('json'):
                text = text[4:]
        return json.loads(text.strip())
    except Exception as e:
        logger.warning('千问画面分析失败: %s', e)
        return {'category': 'none', 'confidence': 0, 'reason': f'分析失败: {e}'}


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def analyze_video(request):
    """接收监控画面抽帧，调千问视觉模型判断行为类别，写入识别事件表。

    请求体：
    - frame: JPEG 帧的 base64（可含 data:image/jpeg;base64, 前缀）
    - sourceId: 关联的视频源 ID（可选）
    - timestampSec: 视频内时间戳（秒，可选，写入事件备注）
    """
    frame = str(request.data.get('frame', '')).strip()
    source_id = request.data.get('sourceId')
    timestamp_sec = request.data.get('timestampSec')

    # 兼容带 data URI 前缀的帧
    if frame.startswith('data:'):
        frame = frame.split(',', 1)[-1]
    if len(frame) < 100:
        return Response({'detected': False, 'reason': '缺少有效画面帧'}, status=status.HTTP_400_BAD_REQUEST)

    categories = list(BehaviorCategory.objects.filter(state='configured').order_by('index'))
    if not categories:
        return Response({'detected': False, 'reason': '尚无已配置的行为类别'})

    result = _call_qwen_vl(frame, _build_prompt(categories))
    code = str(result.get('category', 'none'))
    confidence = float(result.get('confidence', 0))
    reason = str(result.get('reason', ''))

    # 无事件或类别未配置：只返回结果不落库
    category = next((c for c in categories if c.code == code), None)
    if category is None:
        return Response({'detected': False, 'reason': reason or '画面中未识别到已配置的护理行为'})

    source = None
    if source_id:
        source = VideoSource.objects.filter(id=source_id).first()

    note = f'演示视频 {float(timestamp_sec):.0f}s' if timestamp_sec is not None else ''
    now = timezone.now()

    # 合并窗口内命中同一行为 → 延长原事件时长
    recent = RecognitionEvent.objects.filter(
        category=category,
        source=source,
        started_at__gte=now - timedelta(seconds=MERGE_WINDOW_SEC),
    ).order_by('-started_at').first()
    if recent:
        recent.ended_at = now
        recent.duration_sec = int((now - recent.started_at).total_seconds())
        recent.save(update_fields=['ended_at', 'duration_sec'])
        return Response({
            'detected': True,
            'extended': True,
            'reason': reason,
            'event': RecognitionEventSerializer(recent).data,
        })

    event = RecognitionEvent.objects.create(
        category=category,
        confidence=confidence,
        started_at=now,
        source=source,
        status='review',
        model_version=QWEN_VL_MODEL,
        note=note,
        origin='demo',
    )

    # 音视频融合：窗口内命中配对音频事件（如协助饮水 × 水声）则关联并提升可信度
    try:
        from apps.core.fusion import link_recognition_event
        link_recognition_event(event)
    except Exception:
        logger.warning('音视频融合失败', exc_info=True)

    return Response({
        'detected': True,
        'extended': False,
        'reason': reason,
        'event': RecognitionEventSerializer(event).data,
    }, status=status.HTTP_201_CREATED)
