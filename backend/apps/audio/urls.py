from django.urls import path
from rest_framework.routers import DefaultRouter

from .analysis_views import analyze_audio
from .views import AudioEventViewSet, AudioInputViewSet

router = DefaultRouter()
router.register('events', AudioEventViewSet, basename='audio-event')
router.register('inputs', AudioInputViewSet, basename='audio-input')

urlpatterns = [
    *router.urls,
    path('analyze/', analyze_audio, name='audio-analyze'),
]
