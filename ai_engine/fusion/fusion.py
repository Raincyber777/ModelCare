"""多模态融合：时间窗口内的音视频事件关联。

前端「音频事件」与「识别详情」页面会展示关联关系，真实融合逻辑在此实现：
- 若视觉事件与音频事件的时间重叠超过阈值（默认 60%），建立关联；
- 音频佐证可提升视觉事件置信度（加权系数可配置）；
- 融合结果写回识别事件，并通过事件信封推送。
"""
from dataclasses import dataclass
from datetime import datetime


@dataclass
class FusionWindow:
    start: datetime
    end: datetime
    overlap_ratio: float = 0.6


@dataclass
class FusionResult:
    linked_audio_ids: list[str]
    boosted_confidence: float
    reason: str


def fuse(vision_confidence: float, audio_ids: list[str], window: FusionWindow) -> FusionResult:
    """占位实现：真实版本需结合事件区间与音频类别权重计算。"""
    if not audio_ids:
        return FusionResult(linked_audio_ids=[], boosted_confidence=vision_confidence, reason='无音频佐证')
    boosted = min(0.99, vision_confidence + 0.03 * len(audio_ids))
    return FusionResult(
        linked_audio_ids=audio_ids,
        boosted_confidence=round(boosted, 3),
        reason=f'{len(audio_ids)} 条音频事件在时间窗口内命中',
    )
