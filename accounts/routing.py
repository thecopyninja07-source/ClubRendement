from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r'ws/investors/$', consumers.InvestorConsumer.as_asgi()),
]