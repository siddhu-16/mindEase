"""
WebSocket routing configuration for MindEase application.
"""

from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(
        r'ws/doctor_chat/(?P<user_id>\d+)/(?P<doctor_id>\d+)/$', 
        consumers.DoctorChatConsumer.as_asgi()
    ),
]

