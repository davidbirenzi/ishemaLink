from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework import status
from core.services import BookingService
from core.models import Shipment, Driver
from django.db.models import Count, Sum

booking_service = BookingService()

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_shipment(request):
    try:
        shipment = booking_service.create_shipment(
            sender_id=request.user.id,
            shipment_data=request.data
        )
        return Response({
            'shipment_id': shipment.id,
            'tracking_code': shipment.tracking_code,
            'tariff': str(shipment.tariff),
            'status': shipment.status
        }, status=status.HTTP_201_CREATED)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([IsAdminUser])
def dashboard_summary(request):
    active_shipments = Shipment.objects.filter(
        status__in=['ASSIGNED', 'IN_TRANSIT']
    ).count()
    
    total_revenue = Shipment.objects.filter(
        status='DELIVERED'
    ).aggregate(Sum('tariff'))['tariff__sum'] or 0
    
    active_drivers = Driver.objects.filter(is_available=False).count()
    
    return Response({
        'active_shipments': active_shipments,
        'active_drivers': active_drivers,
        'total_revenue': str(total_revenue),
        'timestamp': 'now'
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def health_check(request):
    from django.db import connection
    from django.core.cache import cache
    
    db_ok = False
    redis_ok = False
    
    try:
        connection.ensure_connection()
        db_ok = True
    except:
        pass
    
    try:
        cache.set('health_check', 'ok', 10)
        redis_ok = cache.get('health_check') == 'ok'
    except:
        pass
    
    return Response({
        'status': 'healthy' if (db_ok and redis_ok) else 'degraded',
        'database': 'ok' if db_ok else 'error',
        'redis': 'ok' if redis_ok else 'error'
    })

@api_view(['POST'])
@permission_classes([IsAdminUser])
def maintenance_toggle(request):
    from django.core.cache import cache
    mode = request.data.get('enabled', False)
    cache.set('maintenance_mode', mode, None)
    return Response({'maintenance_mode': mode})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def metrics(request):
    return Response({
        'shipments_total': Shipment.objects.count(),
        'shipments_pending': Shipment.objects.filter(status='PENDING').count(),
        'shipments_delivered': Shipment.objects.filter(status='DELIVERED').count(),
    })
