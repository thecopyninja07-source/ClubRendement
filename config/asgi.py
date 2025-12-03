"""
ASGI config for ClubRendement+ project.
WebSocket support with Django Channels.
"""

import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack

# Set Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# Get Django ASGI application
django_asgi_app = get_asgi_application()

# Import WebSocket routing from apps
try:
    from accounts import routing as accounts_routing
    accounts_ws_routes = accounts_routing.websocket_urlpatterns
except ImportError:
    accounts_ws_routes = []

try:
    from dashboard import routing as dashboard_routing
    dashboard_ws_routes = dashboard_routing.websocket_urlpatterns
except ImportError:
    dashboard_ws_routes = []

# Combine all WebSocket routes
all_websocket_routes = accounts_ws_routes + dashboard_ws_routes

# Create ASGI application with WebSocket support
application = ProtocolTypeRouter({
    # HTTP requests go to Django
    "http": django_asgi_app,
    
    # WebSocket requests go through Channels
    "websocket": AuthMiddlewareStack(
        URLRouter(all_websocket_routes)
    ),
})