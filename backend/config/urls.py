from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/system/', include('apps.core.urls')),
    path('api/v1/video/', include('apps.video.urls')),
    path('api/v1/devices/', include('apps.devices.urls')),
    path('api/v1/audio/', include('apps.audio.urls')),
    path('api/v1/recognition/', include('apps.recognition.urls')),
    path('api/v1/records/', include('apps.records.urls')),
    path('api/v1/tasks/', include('apps.tasks.urls')),
    path('api/v1/realtime/', include('apps.realtime.urls')),
]
