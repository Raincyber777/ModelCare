from django.urls import path

from . import views

urlpatterns = [
    path('stream-info/', views.stream_info, name='realtime-stream-info'),
]
