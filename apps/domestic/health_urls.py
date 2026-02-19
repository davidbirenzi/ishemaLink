from django.urls import path
from apps.domestic import views

urlpatterns = [
    path('deep/', views.health_check, name='health-deep'),
]
