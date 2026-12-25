from django.apps import AppConfig


class VideoConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.video'
    label = 'video'
    verbose_name = '视频源'
