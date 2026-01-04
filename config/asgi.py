"""
ASGI config for ClubRendement+ project.
WebSocket support with Django Channels + Static file serving.
"""
import os
import django
from django.core.asgi import get_asgi_application
from django.conf import settings
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack

# Set Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# Setup Django
django.setup()

# Get Django ASGI application
django_asgi_app = get_asgi_application()

# Import WebSocket routing
try:
    from accounts import routing as accounts_routing
    accounts_ws = accounts_routing.websocket_urlpatterns
except ImportError:
    accounts_ws = []

try:
    from dashboard import routing as dashboard_routing
    dashboard_ws = dashboard_routing.websocket_urlpatterns
except ImportError:
    dashboard_ws = []

# Combine all WebSocket routes
websocket_urlpatterns = accounts_ws + dashboard_ws

# ===== 🔥 CRITICAL: Serve static files in development =====
if settings.DEBUG:
    from django.contrib.staticfiles.handlers import ASGIStaticFilesHandler
    django_asgi_app = ASGIStaticFilesHandler(django_asgi_app)

# Create ASGI application
application = ProtocolTypeRouter({
    "http": django_asgi_app,  # Now includes static file serving
    "websocket": AuthMiddlewareStack(
        URLRouter(websocket_urlpatterns)
    ),
})