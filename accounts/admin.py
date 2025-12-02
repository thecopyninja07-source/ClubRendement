from django.contrib import admin
from .models import InvestorProfile

@admin.register(InvestorProfile)
class InvestorProfileAdmin(admin.ModelAdmin):
    list_display = ('user_email', 'get_full_name', 'phone', 'country', 'investment_type', 'budget', 'status')
    list_filter = ('country', 'investment_type', 'status', 'priority', 'created_at')
    search_fields = ('user__email', 'user__first_name', 'user__last_name', 'phone')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Informations utilisateur', {
            'fields': ('user',)
        }),
        ('Informations de contact', {
            'fields': ('profile_photo', 'phone', 'country', 'years_abroad')
        }),
        ('Préférences d\'investissement', {
            'fields': ('investment_type', 'budget', 'property_preference', 'zone', 'notes')
        }),
        ('Suivi administratif', {
            'fields': ('status', 'priority', 'created_at', 'updated_at')
        }),
    )
    
    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'Email'
    
    def get_full_name(self, obj):
        return obj.user.get_full_name()
    get_full_name.short_description = 'Nom complet'