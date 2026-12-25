from django.db.models import Q
from rest_framework import viewsets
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

    def get_queryset(self):
        return ModelRegistry.objects.all().order_by('kind', 'name')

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
