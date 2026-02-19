from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from core.models import Payment, Shipment
from core.services import BookingService
from drf_spectacular.utils import extend_schema

booking_service = BookingService()

@extend_schema(
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'shipment_id': {'type': 'integer'},
                'phone_number': {'type': 'string'},
                'provider': {'type': 'string', 'enum': ['MTN', 'AIRTEL']}
            }
        }
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def initiate_payment(request):
    try:
        result = booking_service.process_payment_and_assign(
            shipment_id=request.data['shipment_id'],
            payment_data={
                'phone_number': request.data['phone_number'],
                'provider': request.data['provider']
            }
        )
        return Response(result, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

@extend_schema(
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'transaction_id': {'type': 'string'},
                'status': {'type': 'string'},
                'provider_reference': {'type': 'string'}
            }
        }
    }
)
@api_view(['POST'])
@permission_classes([AllowAny])
def payment_webhook(request):
    transaction_id = request.data.get('transaction_id')
    payment_status = request.data.get('status')
    
    try:
        payment = Payment.objects.get(transaction_id=transaction_id)
        
        if payment_status == 'SUCCESS':
            booking_service.confirm_payment_and_dispatch(payment.id)
        else:
            booking_service.handle_payment_failure(payment.id)
        
        return Response({'status': 'processed'}, status=status.HTTP_200_OK)
    except Payment.DoesNotExist:
        return Response({'error': 'Payment not found'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
