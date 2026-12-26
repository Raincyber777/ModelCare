from rest_framework.routers import DefaultRouter
from django.urls import path

from .analysis_views import analyze_video
from .views import VideoSourceViewSet

router = DefaultRouter()
router.register('sources', VideoSourceViewSet, basename='video-source')

urlpatterns = [
    *router.urls,
    path('analyze/', analyze_video, name='video-analyze'),
]
