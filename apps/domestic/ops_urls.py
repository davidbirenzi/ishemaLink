from django.urls import path
from apps.domestic import views

urlpatterns = [
    path('metrics/', views.metrics, name='metrics'),
    path('maintenance/toggle/', views.maintenance_toggle, name='maintenance-toggle'),
]
