from django.urls import path
from apps.analytics import views

urlpatterns = [
    path('routes/top/', views.top_routes, name='top-routes'),
    path('commodities/breakdown/', views.commodity_breakdown, name='commodity-breakdown'),
    path('revenue/heatmap/', views.revenue_heatmap, name='revenue-heatmap'),
    path('drivers/leaderboard/', views.driver_leaderboard, name='driver-leaderboard'),
]
