"""
URL configuration for config project.
"""
from django.contrib import admin
from django.urls import path, include
from accounts.views import (
    register_investor, 
    registration_success, 
    home_view, 
    generate_calendly_link,
    calendly_scheduling  # ✅ On a retiré calendly_webhook
)
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # User registration flow
    path('register/', register_investor, name='register_investor'),
    path('register/calendly/<int:investor_id>/', calendly_scheduling, name='calendly_scheduling'),
    path('register/success/', registration_success, name='registration_success'),
    path("journal/", include("blog.urls", namespace="blog")),
    # Home
    path('', home_view, name='home'),
    
    # API
    path('accounts/generate-calendly/<int:investor_id>/', generate_calendly_link, name='generate_calendly'),
    
    # Dev tools
    path("__reload__/", include("django_browser_reload.urls")),
    
    
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)