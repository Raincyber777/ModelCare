from rest_framework import viewsets

from .models import AudioEvent, AudioInput
from .serializers import AudioEventSerializer, AudioInputSerializer


class AudioInputViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AudioInput.objects.all()
    serializer_class = AudioInputSerializer


class AudioEventViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = AudioEventSerializer

    def get_queryset(self):
        qs = AudioEvent.objects.select_related('linked_event').all()
        event_type = self.request.query_params.get('type')
        linked = self.request.query_params.get('linked')
        if event_type:
            qs = qs.filter(event_type=event_type)
        if linked == 'linked':
            qs = qs.filter(linked_event__isnull=False)
        elif linked == 'unlinked':
            qs = qs.filter(linked_event__isnull=True)
        return qs
