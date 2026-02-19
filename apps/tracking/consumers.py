import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from core.models import Shipment, Driver

class TrackingConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.tracking_code = self.scope['url_route']['kwargs']['tracking_code']
        self.room_group_name = f'tracking_{self.tracking_code}'
        
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()
    
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        data = json.loads(text_data)
        location = await self.get_location(self.tracking_code)
        
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'location_update',
                'location': location
            }
        )
    
    async def location_update(self, event):
        await self.send(text_data=json.dumps(event['location']))
    
    @database_sync_to_async
    def get_location(self, tracking_code):
        try:
            shipment = Shipment.objects.select_related('driver').get(
                tracking_code=tracking_code
            )
            if shipment.driver:
                return {
                    'lat': float(shipment.driver.current_location_lat or 0),
                    'lng': float(shipment.driver.current_location_lng or 0),
                    'status': shipment.status
                }
        except Shipment.DoesNotExist:
            pass
        return {'lat': 0, 'lng': 0, 'status': 'UNKNOWN'}
