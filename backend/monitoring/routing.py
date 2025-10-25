from django.urls import path
from channels.routing import URLRouter
from . import consumers

websocket_urlpatterns = [
    path('ws/monitoring/<uuid:session_id>/', consumers.MonitoringConsumer.as_asgi()),
]
