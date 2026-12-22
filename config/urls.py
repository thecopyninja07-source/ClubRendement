# config/urls.py
from django.contrib import admin
from django.urls import path, include
from accounts.views import (
    register_investor, 
    registration_success, 
    home_view, 
    generate_calendly_link,
    calendly_scheduling,
    notre_approche_view,
    communaute_view
)
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Grappelli admin interface
    path('grappelli/', include('grappelli.urls')),
    
    # Admin
    path('admin/', admin.site.urls),
    
    # User registration flow
    path('register/', register_investor, name='register_investor'),
    path('register/calendly/<int:investor_id>/', calendly_scheduling, name='calendly_scheduling'),
    path('register/success/<int:investor_id>/', registration_success, name='registration_success'),  # ✅ AJOUTÉ investor_id
    
    # Home
    path('', home_view, name='home'),
    
    # API
    path('accounts/generate-calendly/<int:investor_id>/', generate_calendly_link, name='generate_calendly'),
    
    # Blog
    path('journal/', include('blog.urls', namespace='blog')),
    
    # Dev tools
    path('__reload__/', include('django_browser_reload.urls')),
    
    # Other pages
    path('notre-approche/', notre_approche_view, name='notre_approche'),
    path('communaute/', communaute_view, name='communaute'),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)