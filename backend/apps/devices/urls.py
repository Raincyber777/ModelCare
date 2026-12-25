from rest_framework.routers import DefaultRouter

from .views import EdgeDeviceViewSet

router = DefaultRouter()
router.register('edge', EdgeDeviceViewSet, basename='edge-device')

urlpatterns = router.urls
