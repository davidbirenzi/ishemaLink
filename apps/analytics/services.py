from django.db.models import Count, Sum, Avg, Q
from django.db.models.functions import TruncDate
from core.models import Shipment, Driver
from decimal import Decimal

class AnalyticsService:
    def get_top_routes(self, limit=10):
        routes = Shipment.objects.values(
            'origin_district', 'destination_district'
        ).annotate(
            count=Count('id'),
            total_weight=Sum('cargo_weight')
        ).order_by('-count')[:limit]
        
        return list(routes)
    
    def get_commodity_breakdown(self):
        commodities = Shipment.objects.values('cargo_type').annotate(
            count=Count('id'),
            total_weight=Sum('cargo_weight'),
            total_value=Sum('cargo_value')
        ).order_by('-total_weight')
        
        return list(commodities)
    
    def get_revenue_heatmap(self):
        revenue_by_sector = Shipment.objects.filter(
            status='DELIVERED'
        ).values('origin_sector').annotate(
            revenue=Sum('tariff'),
            shipment_count=Count('id')
        ).order_by('-revenue')
        
        return list(revenue_by_sector)
    
    def get_driver_leaderboard(self, limit=20):
        drivers = Driver.objects.annotate(
            total_deliveries=Count(
                'shipment',
                filter=Q(shipment__status='DELIVERED')
            ),
            on_time_deliveries=Count(
                'shipment',
                filter=Q(
                    shipment__status='DELIVERED',
                    shipment__delivery_time__lte=shipment__pickup_time
                )
            )
        ).order_by('-total_deliveries')[:limit]
        
        result = []
        for driver in drivers:
            on_time_rate = 0
            if driver.total_deliveries > 0:
                on_time_rate = (driver.on_time_deliveries / driver.total_deliveries) * 100
            
            result.append({
                'driver_id': driver.id,
                'name': driver.user.get_full_name(),
                'total_deliveries': driver.total_deliveries,
                'on_time_rate': round(on_time_rate, 2)
            })
        
        return result
