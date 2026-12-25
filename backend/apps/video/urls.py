from rest_framework.routers import DefaultRouter

from .views import VideoSourceViewSet

router = DefaultRouter()
router.register('sources', VideoSourceViewSet, basename='video-source')

urlpatterns = router.urls
