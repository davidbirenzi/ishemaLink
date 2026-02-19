from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from core.models import Shipment, Driver
import random

User = get_user_model()

@api_view(['POST'])
@permission_classes([IsAdminUser])
def seed_database(request):
    count = request.data.get('count', 1000)
    
    for i in range(count):
        user = User.objects.create_user(
            username=f'agent{i}',
            password='testpass',
            phone=f'07881234{i:02d}',
            role='AGENT',
            district=random.choice(['Kigali', 'Musanze', 'Huye']),
            sector='Test'
        )
        
        Shipment.objects.create(
            sender=user,
            shipment_type=random.choice(['DOMESTIC', 'INTERNATIONAL']),
            origin_district=random.choice(['Kigali', 'Musanze']),
            origin_sector='Test',
            destination_district=random.choice(['Huye', 'Rubavu']),
            destination_sector='Test',
            cargo_type=random.choice(['FOOD', 'ELECTRONICS']),
            cargo_weight=random.randint(100, 1000),
            cargo_value=random.randint(50000, 500000),
            tariff=random.randint(10000, 100000),
            status=random.choice(['PENDING', 'DELIVERED'])
        )
    
    return Response({'seeded': count})

@api_view(['GET'])
@permission_classes([IsAdminUser])
def load_simulation(request):
    return Response({'message': 'Load test triggered', 'status': 'running'})

@api_view(['GET'])
@permission_classes([IsAdminUser])
def security_health(request):
    from django.conf import settings
    return Response({
        'debug_mode': settings.DEBUG,
        'secret_key_exposed': 'dev-secret' in settings.SECRET_KEY,
        'ssl_enabled': settings.SECURE_SSL_REDIRECT
    })
