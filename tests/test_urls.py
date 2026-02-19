from django.urls import path
from tests import test_views

urlpatterns = [
    path('seed/', test_views.seed_database, name='seed-db'),
    path('load-simulation/', test_views.load_simulation, name='load-sim'),
    path('security-health/', test_views.security_health, name='security-health'),
]
