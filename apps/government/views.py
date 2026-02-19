from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from apps.government.services import RRAConnector, RURAConnector
from core.models import Shipment
from drf_spectacular.utils import extend_schema

rra = RRAConnector()
rura = RURAConnector()

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def sign_receipt(request):
    result = rra.sign_receipt(
        amount=request.data['amount'],
        transaction_id=request.data['transaction_id']
    )
    return Response(result)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def verify_license(request, license_no):
    is_valid = rura.verify_license(license_no)
    return Response({'license': license_no, 'valid': is_valid})

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_manifest(request):
    shipment = Shipment.objects.get(id=request.data['shipment_id'])
    manifest = rra.generate_customs_manifest(shipment)
    return Response({'manifest': manifest}, status=status.HTTP_200_OK)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def audit_log(request):
    logs = [
        {'timestamp': '2024-01-15T10:30:00', 'action': 'EBM_SIGNATURE', 'user': 'agent001'},
        {'timestamp': '2024-01-15T11:00:00', 'action': 'LICENSE_CHECK', 'user': 'system'},
    ]
    return Response({'logs': logs})
