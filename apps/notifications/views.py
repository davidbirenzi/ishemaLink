from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from apps.notifications.services import NotificationService

notification_service = NotificationService()

@api_view(['POST'])
@permission_classes([IsAdminUser])
def broadcast(request):
    result = notification_service.broadcast_to_drivers(request.data['message'])
    return Response(result)
