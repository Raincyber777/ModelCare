from rest_framework.routers import DefaultRouter

from .views import AudioEventViewSet, AudioInputViewSet

router = DefaultRouter()
router.register('events', AudioEventViewSet, basename='audio-event')
router.register('inputs', AudioInputViewSet, basename='audio-input')

urlpatterns = router.urls
