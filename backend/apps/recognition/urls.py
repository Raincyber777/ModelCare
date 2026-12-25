from rest_framework.routers import DefaultRouter

from .views import BehaviorCategoryViewSet, ModelRegistryViewSet, RecognitionEventViewSet

router = DefaultRouter()
router.register('events', RecognitionEventViewSet, basename='recognition-event')
router.register('categories', BehaviorCategoryViewSet, basename='behavior-category')
router.register('models', ModelRegistryViewSet, basename='model-registry')

urlpatterns = router.urls
