from django.urls import path
from apps.notifications import views

urlpatterns = [
    path('broadcast/', views.broadcast, name='broadcast'),
]
