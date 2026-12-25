"""音频事件识别流水线骨架：采集 → 重采样 → 特征 → 事件分类。"""
from dataclasses import dataclass
from typing import Callable, Protocol


@dataclass
class AudioInputConfig:
    input_id: str
    device: str | None = None
    sample_rate: int = 16_000
    window_seconds: float = 2.0


class AudioClassifier(Protocol):
    def load(self, model_path: str) -> None: ...

    def predict(self, samples: bytes) -> list[dict]: ...


class AudioPipeline:
    """环境音频识别流水线。

    真实实现建议：
    - 未检测到采集设备时保持 status=unconfigured，不得伪造在线状态；
    - 使用 Librosa 提取 log-mel 特征，交给 ONNX 模型分类；
    - 仅输出已确认类别（call / water / impact），其余类别等待业务确认；
    - 事件与视频事件在时间窗口内做融合判断（见 ai_engine.fusion）。
    """

    def __init__(self, config: AudioInputConfig, classifier: AudioClassifier, emit: Callable[[dict], None]):
        self.config = config
        self.classifier = classifier
        self.emit = emit
        self._running = False

    def start(self) -> None:
        raise NotImplementedError('音频流水线尚未实现：需要接入采集设备与音频模型。')

    def stop(self) -> None:
        self._running = False

    def health(self) -> dict:
        return {
            'inputId': self.config.input_id,
            'status': 'unconfigured',
            'sampleRate': self.config.sample_rate,
            'channels': None,
        }
