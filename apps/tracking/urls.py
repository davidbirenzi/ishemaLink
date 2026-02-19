from django.urls import path
from apps.tracking import views

urlpatterns = [
    path('<str:tracking_code>/live/', views.live_tracking, name='live-tracking'),
]
