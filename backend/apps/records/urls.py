from django.urls import path

from . import views

urlpatterns = [
    path('summary/', views.records_summary, name='records-summary'),
    path('export/', views.records_export, name='records-export'),
]
