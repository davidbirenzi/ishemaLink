from django.urls import path
from apps.international import views

urlpatterns = [
    path('', views.international_list, name='international-list'),
]
