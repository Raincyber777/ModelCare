from rest_framework import mixins, viewsets

from .models import LabelReport, ServiceTicket
from .serializers import LabelReportSerializer, ServiceTicketSerializer


class ServiceTicketViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    """服务工单：识别事件可转化为工单并跟踪处理状态。"""

    queryset = ServiceTicket.objects.select_related('related_event').all()
    serializer_class = ServiceTicketSerializer


class LabelReportViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, viewsets.GenericViewSet):
    """标签上报：护理人员对识别结果的标注与纠错。"""

    queryset = LabelReport.objects.all()
    serializer_class = LabelReportSerializer
