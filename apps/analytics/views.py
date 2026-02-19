from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from apps.analytics.services import AnalyticsService

analytics_service = AnalyticsService()

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def top_routes(request):
    routes = analytics_service.get_top_routes()
    return Response({'routes': routes})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def commodity_breakdown(request):
    commodities = analytics_service.get_commodity_breakdown()
    return Response({'commodities': commodities})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def revenue_heatmap(request):
    heatmap = analytics_service.get_revenue_heatmap()
    return Response({'heatmap': heatmap})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def driver_leaderboard(request):
    leaderboard = analytics_service.get_driver_leaderboard()
    return Response({'leaderboard': leaderboard})
