from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from core.models import Shipment

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def live_tracking(request, tracking_code):
    try:
        shipment = Shipment.objects.select_related('driver').get(
            tracking_code=tracking_code
        )
        data = {
            'tracking_code': tracking_code,
            'status': shipment.status,
            'location': None
        }
        
        if shipment.driver:
            data['location'] = {
                'lat': float(shipment.driver.current_location_lat or 0),
                'lng': float(shipment.driver.current_location_lng or 0)
            }
        
        return Response(data)
    except Shipment.DoesNotExist:
        return Response({'error': 'Shipment not found'}, status=404)
