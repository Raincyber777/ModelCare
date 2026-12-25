from rest_framework.routers import DefaultRouter

from .views import LabelReportViewSet, ServiceTicketViewSet

router = DefaultRouter()
router.register('tickets', ServiceTicketViewSet, basename='service-ticket')
router.register('labels', LabelReportViewSet, basename='label-report')

urlpatterns = router.urls
