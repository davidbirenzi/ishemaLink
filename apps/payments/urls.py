from django.urls import path
from apps.payments import views

urlpatterns = [
    path('initiate/', views.initiate_payment, name='initiate-payment'),
    path('webhook/', views.payment_webhook, name='payment-webhook'),
]
