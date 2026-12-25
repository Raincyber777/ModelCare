"""视频识别流水线骨架：RTSP → 解码 → 抽帧 → 模型推理 → 事件输出。"""
from dataclasses import dataclass
from typing import Callable, Protocol


@dataclass
class VideoSourceConfig:
    source_id: str
    rtsp_url: str
    sample_fps: int = 5
    resolution: str = '1280×720'


class FrameDetector(Protocol):
    """视觉模型适配层：ONNX Runtime / PyTorch / TensorRT 均可实现该协议。"""

    def load(self, model_path: str) -> None: ...

    def infer(self, frame: bytes) -> list[dict]: ...


class VideoPipeline:
    """单个视频源的识别流水线。

    真实实现建议：
    - 使用 FFmpeg 拉流并解码为 BGR 帧；
    - 按 sample_fps 抽帧，避免重复计算；
    - 调用 FrameDetector 得到行为候选，再做时序平滑与置信度阈值过滤；
    - 结果通过 emit 交给本地缓存队列，由同步模块补传。
    """

    def __init__(self, config: VideoSourceConfig, detector: FrameDetector, emit: Callable[[dict], None]):
        self.config = config
        self.detector = detector
        self.emit = emit
        self._running = False

    def start(self) -> None:
        raise NotImplementedError('视频流水线尚未实现：需要接入 FFmpeg / OpenCV 与真实模型。')

    def stop(self) -> None:
        self._running = False

    def health(self) -> dict:
        return {
            'sourceId': self.config.source_id,
            'running': self._running,
            'fps': 0,
            'latencyMs': None,
            'decoder': 'not_initialized',
        }
