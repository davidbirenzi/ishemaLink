from django.urls import path
from apps.domestic import views

urlpatterns = [
    path('create/', views.create_shipment, name='create-shipment'),
]
