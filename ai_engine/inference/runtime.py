"""推理运行时适配：ONNX Runtime / PyTorch / TensorRT 的统一加载入口。

注意：设备型号与算力必须来自实际配置（见 EdgeDevice.hardware_model / tops），
不得根据型号猜测算力；未识别的加速卡应回退到 CPU 或拒绝加载。
"""
from dataclasses import dataclass
from pathlib import Path


@dataclass
class RuntimeInfo:
    name: str
    version: str | None
    device: str | None
    available: bool


def detect_runtimes() -> list[RuntimeInfo]:
    """探测当前环境可用的推理运行时（未安装时返回 available=False）。"""
    runtimes: list[RuntimeInfo] = []

    try:  # pragma: no cover - 依赖可选安装
        import onnxruntime

        runtimes.append(
            RuntimeInfo('onnxruntime', getattr(onnxruntime, '__version__', None), 'cpu', True)
        )
    except ImportError:
        runtimes.append(RuntimeInfo('onnxruntime', None, None, False))

    try:  # pragma: no cover
        import torch

        device = 'cuda' if torch.cuda.is_available() else 'cpu'
        runtimes.append(RuntimeInfo('torch', torch.__version__, device, True))
    except ImportError:
        runtimes.append(RuntimeInfo('torch', None, None, False))

    return runtimes


def resolve_model_path(kind: str, filename: str) -> Path:
    """模型文件统一位于仓库根目录 models/<video|audio>/。"""
    return Path(__file__).resolve().parents[2] / 'models' / kind / filename
