from rest_framework import viewsets

from .models import EdgeDevice
from .serializers import EdgeDeviceSerializer


class EdgeDeviceViewSet(viewsets.ModelViewSet):
    """边缘节点：列表、详情与硬件信息登记（状态字段由节点上报）。"""

    queryset = EdgeDevice.objects.all()
    serializer_class = EdgeDeviceSerializer
