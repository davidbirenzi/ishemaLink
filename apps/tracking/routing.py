from django.urls import re_path
from apps.tracking import consumers

websocket_urlpatterns = [
    re_path(r'ws/tracking/(?P<tracking_code>\w+)/$', consumers.TrackingConsumer.as_asgi()),
]
