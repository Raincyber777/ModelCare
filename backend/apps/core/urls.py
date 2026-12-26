from django.urls import path

from . import auth_views, views

urlpatterns = [
    path('health/', views.health, name='system-health'),
    path('auth/login/', auth_views.login, name='auth-login'),
    path('auth/me/', auth_views.me, name='auth-me'),
    path('auth/logout/', auth_views.logout, name='auth-logout'),
    path('overview/', views.overview, name='system-overview'),
    path('trend/', views.trend, name='system-trend'),
    path('info/', views.system_info, name='system-info'),
    path('cache/', views.cache_status, name='cache-status'),
    path('cache/batches/', views.cache_batches, name='cache-batches'),
    path('cache/sync/', views.cache_sync, name='cache-sync'),
    path('cache/batches/<str:batch_id>/retry/', views.cache_retry, name='cache-retry'),
    path('cache/auto-resume/', views.cache_auto_resume, name='cache-auto-resume'),
]
