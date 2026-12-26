import hashlib
import os
import re
from pathlib import Path

from django.conf import settings
from django.db.models import Q
from rest_framework import parsers, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import BehaviorCategory, ModelRegistry, RecognitionEvent
from .serializers import BehaviorCategorySerializer, ModelRegistrySerializer, RecognitionEventSerializer


class BehaviorCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = BehaviorCategory.objects.all()
    serializer_class = BehaviorCategorySerializer
    pagination_class = None


class RecognitionEventViewSet(viewsets.ModelViewSet):
    """识别事件查询与人工复核。推理结果由边缘节点写入，此处不做解码/推理。"""

    serializer_class = RecognitionEventSerializer

    def get_queryset(self):
        qs = RecognitionEvent.objects.select_related('category', 'source').prefetch_related('audio_events')
        params = self.request.query_params
        search = params.get('search', '').strip()
        if search:
            qs = qs.filter(
                Q(category__name__icontains=search)
                | Q(source__name__icontains=search)
                | Q(source__area__icontains=search)
            )
        if params.get('categoryCode'):
            qs = qs.filter(category__code=params['categoryCode'])
        if params.get('sourceId'):
            qs = qs.filter(source_id=params['sourceId'])
        if params.get('status'):
            qs = qs.filter(status=params['status'])
        if params.get('minConfidence'):
            qs = qs.filter(confidence__gte=float(params['minConfidence']))
        if params.get('from'):
            qs = qs.filter(started_at__gte=params['from'])
        if params.get('to'):
            qs = qs.filter(started_at__lte=params['to'])
        if params.get('sort') == 'confidence_desc':
            return qs.order_by('-confidence')
        if params.get('sort') == 'time_asc':
            return qs.order_by('started_at')
        return qs.order_by('-started_at')

    @action(detail=True, methods=['post'])
    def review(self, request, pk=None):
        event = self.get_object()
        action_name = request.data.get('action')
        if action_name not in ('confirm', 'dismiss'):
            return Response({'detail': 'action 需为 confirm 或 dismiss'}, status=400)
        event.status = 'confirmed' if action_name == 'confirm' else 'invalid'
        event.save(update_fields=['status'])
        return Response(self.get_serializer(event).data)


class ModelRegistryViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ModelRegistrySerializer
    pagination_class = None

    # 允许导入的权重格式（扩展名 → 登记格式名）
    MODEL_FILE_EXTS = {
        '.onnx': 'ONNX',
        '.pt': 'PyTorch',
        '.pth': 'PyTorch',
        '.engine': 'TensorRT',
        '.plan': 'TensorRT',
        '.tflite': 'TFLite',
        '.safetensors': 'Safetensors',
    }
    MAX_FILE_BYTES = 500 * 1024 * 1024

    def get_queryset(self):
        ensure_cloud_models()
        return ModelRegistry.objects.all().order_by('kind', 'name')

    @action(detail=False, methods=['post'], parser_classes=[parsers.MultiPartParser, parsers.FormParser], url_path='import')
    def import_model(self, request):
        """上传模型权重文件：落盘到 models/{kind}/，流式计算 SHA-256 并登记注册表。

        同 kind+name+version 重复导入时覆盖旧登记（幂等），用于权重迭代更新。
        """
        upload = request.FILES.get('file')
        if not upload:
            return Response({'detail': '请选择要导入的模型文件'}, status=status.HTTP_400_BAD_REQUEST)
        kind = request.data.get('kind', 'video')
        if kind not in ('video', 'audio'):
            return Response({'detail': 'kind 需为 video 或 audio'}, status=status.HTTP_400_BAD_REQUEST)

        ext = Path(upload.name).suffix.lower()
        fmt = self.MODEL_FILE_EXTS.get(ext)
        if not fmt:
            allowed = ' / '.join(sorted(self.MODEL_FILE_EXTS))
            return Response(
                {'detail': f'不支持的文件类型「{ext or "无后缀"}」，仅支持 {allowed}'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if upload.size > self.MAX_FILE_BYTES:
            return Response({'detail': '模型文件超过 500 MB 上限'}, status=status.HTTP_400_BAD_REQUEST)

        name = (request.data.get('name') or Path(upload.name).stem).strip()[:64] or 'model'
        version = (request.data.get('version') or 'v1.0').strip()[:32] or 'v1.0'
        # 防目录穿越/非法文件名：仅保留中文、字母数字、点与连字符
        safe_name = re.sub(r'[^\w一-鿿.-]+', '-', name).strip('-') or 'model'
        safe_version = re.sub(r'[^\w.-]+', '-', version).strip('-') or 'v1.0'

        target_dir = Path(settings.BASE_DIR).parent / 'models' / kind
        target_dir.mkdir(parents=True, exist_ok=True)
        target = target_dir / f'{safe_name}-{safe_version}{ext}'

        digest = hashlib.sha256()
        size = 0
        with target.open('wb') as fh:
            for chunk in upload.chunks():
                fh.write(chunk)
                digest.update(chunk)
                size += len(chunk)
        size_mb = round(size / 1024 / 1024, 1)

        model = ModelRegistry.objects.filter(kind=kind, name=name, version=version).first()
        if model is None:
            model = ModelRegistry(kind=kind, name=name, version=version)
        model.format = fmt
        model.file_state = 'verified'
        model.load_state = 'unloaded'
        model.size_mb = size_mb
        model.origin = 'live'
        model.description = (
            f'手动导入 · SHA-256 {digest.hexdigest()[:12]}… · 已存至 models/{kind}/{target.name}'
        )
        model.save()
        return Response(self.get_serializer(model).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def toggle(self, request, pk=None):
        model = self.get_object()
        model.enabled = bool(request.data.get('enabled', not model.enabled))
        model.save(update_fields=['enabled'])
        return Response(self.get_serializer(model).data)

    @action(detail=True, methods=['post'], url_path='load')
    def load(self, request, pk=None):
        """加载/卸载模型：仅更新状态，真实加载指令下发给边缘节点。"""
        model = self.get_object()
        action_name = request.data.get('action', 'load')
        if action_name == 'load':
            model.load_state = 'failed' if model.file_state == 'missing' else 'loaded'
        else:
            model.load_state = 'unloaded'
        model.save(update_fields=['load_state'])
        return Response(self.get_serializer(model).data)


# 实际在用的云端推理模型（阿里云百炼 DashScope），登记进注册表供模型管理页展示。
CLOUD_MODELS = [
    {
        'kind': 'video',
        'version': 'qwen3-vl-plus',
        'name': '千问视觉大模型',
        'format': '云端 API',
        'runtime': 'DashScope 云端',
        'description': '阿里云百炼视觉大模型。演示回放抽帧经该模型完成护理行为识别，无需本地权重文件。',
    },
    {
        'kind': 'audio',
        'version': 'qwen-plus',
        'name': '千问音频理解模型',
        'format': '云端 API',
        'runtime': 'DashScope 云端',
        'description': '阿里云百炼文本/音频理解模型。麦克风与演示音轨特征（音量/峰值/主频）经该模型判别声音事件。',
    },
]


def ensure_cloud_models():
    """把云端在用模型登记进注册表（幂等：仅补缺，不覆盖用户对已登记项的启停状态）。"""
    created = False
    for item in CLOUD_MODELS:
        _, was_created = ModelRegistry.objects.get_or_create(
            kind=item['kind'],
            version=item['version'],
            defaults={
                'name': item['name'],
                'format': item['format'],
                'runtime': item['runtime'],
                'file_state': 'verified',
                'load_state': 'loaded',
                'enabled': True,
                'origin': 'live',
                'description': item['description'],
            },
        )
        created = created or was_created
    return created
