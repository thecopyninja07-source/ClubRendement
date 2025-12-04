# accounts/admin.py
from django.contrib import admin
from django import forms
import json
from django.utils import timezone
from datetime import timedelta, datetime
from django.core.exceptions import ValidationError
from .models import InvestorProfile

@admin.register(InvestorProfile)
class InvestorProfileAdmin(admin.ModelAdmin):
    class Media:
        css = {
            'all': (
                'https://cdn.jsdelivr.net/npm/flatpickr/dist/flatpickr.min.css',
                'css/dist/admin_custom.css',  # ✅ Fixed: no leading /
            )
        }
        js = (
            'https://cdn.jsdelivr.net/npm/flatpickr/dist/flatpickr.min.js',
            'https://cdn.jsdelivr.net/npm/flatpickr/dist/l10n/fr.js',
            'js/admin_calendar.js',  # ✅ Fixed: no leading /
        )

    list_display = ('user_email', 'get_full_name', 'phone', 'country', 'investment_type', 'budget', 'status', 'get_appointment_status')
    list_filter = ('country', 'investment_type', 'status', 'priority', 'created_at', 'appointment_status')
    search_fields = ('user__email', 'user__first_name', 'user__last_name', 'phone')
    readonly_fields = ('created_at', 'updated_at', 'appointment_confirmed_at', 'appointment_completed_at')

    fieldsets = (
        ('Informations utilisateur', {'fields': ('user',)}),
        ('Informations de contact', {'fields': ('profile_photo', 'phone', 'country', 'years_abroad')}),
        ('Préférences d\'investissement', {'fields': ('investment_type', 'budget', 'property_preference', 'zone', 'notes')}),
        ('📅 Rendez-vous', {'fields': (
            'appointment_datetime',
            'appointment_duration',
            'appointment_status',
            'appointment_notes',
            'appointment_confirmed_at',
            'appointment_completed_at'
        )}),
        ('Suivi administratif', {'fields': ('status', 'priority', 'created_at', 'updated_at')}),
    )

    def get_form(self, request, obj=None, **kwargs):
        """Custom form - Show times in admin's current timezone"""
        form = super().get_form(request, obj, **kwargs)

        # DateTimeField with proper input formats
        form.base_fields['appointment_datetime'] = forms.DateTimeField(
            required=False,
            input_formats=['%d/%m/%Y %H:%M'],
            widget=forms.DateTimeInput(
                attrs={
                    'class': 'datetimepicker',
                    'placeholder': 'Cliquez pour choisir date et heure',
                    'autocomplete': 'off'
                },
                format='%d/%m/%Y H:i'
            )
        )

        # Pre-fill existing value - Convert from UTC to admin's timezone
        if obj and obj.appointment_datetime:
            # Convert UTC to admin's current timezone
            local_dt = timezone.localtime(obj.appointment_datetime)
            form.base_fields['appointment_datetime'].initial = local_dt.strftime('%d/%m/%Y %H:%M')

        return form

    def changeform_view(self, request, object_id=None, form_url='', extra_context=None):
        """Add calendar config - Use admin's current time"""
        extra_context = extra_context or {}
        
        # Get current time in admin's timezone
        now_local = timezone.localtime(timezone.now())
        
        extra_context['calendar_config'] = json.dumps({
            'minDate': 'today',
            'enableTime': True,
            'dateFormat': 'd/m/Y H:i',
            'time_24hr': True,
            'minuteIncrement': 15,
            'defaultHour': now_local.hour,
            'defaultMinute': now_local.minute,
            'locale': 'fr',
            'hourIncrement': 1,
        })
        
        # Fetch busy slots
        extra_context['busy_slots'] = json.dumps(self.get_busy_slots())
        
        return super().changeform_view(request, object_id, form_url, extra_context)

    def get_busy_slots(self):
        """Get all booked slots (scheduled or confirmed)"""
        busy_slots = []
        appointments = InvestorProfile.objects.filter(
            appointment_datetime__isnull=False,
            appointment_status__in=['scheduled', 'confirmed']
        )
        for app in appointments:
            if app.appointment_datetime:
                start = app.appointment_datetime
                end = start + timedelta(minutes=app.appointment_duration + 45)  # 45 min buffer
                busy_slots.append({
                    'from': start.isoformat(),
                    'to': end.isoformat()
                })
        return busy_slots

    def save_model(self, request, obj, form, change):
        """
        Simplified save - Just check for exact duplicate times
        """
        # Get the appointment datetime from form
        appointment_str = form.cleaned_data.get('appointment_datetime')
        
        if appointment_str:
            try:
                # Parse the string as admin's local time
                naive_dt = datetime.strptime(str(appointment_str), '%d/%m/%Y %H:%M')
                
                # Make it aware in admin's timezone, then convert to UTC
                local_dt = timezone.make_aware(naive_dt)
                obj.appointment_datetime = local_dt
            except (ValueError, TypeError):
                # If already a datetime object, use it
                pass
        
        # SIMPLE DUPLICATE CHECK: Only check exact same datetime
        if obj.appointment_datetime:
            # Query for exact same datetime
            query = InvestorProfile.objects.filter(
                appointment_datetime=obj.appointment_datetime
            )
            
            # Exclude current object if editing
            if change:
                query = query.exclude(pk=obj.pk)
            
            if query.exists():
                # Convert to local time for error message
                local_dt = timezone.localtime(obj.appointment_datetime)
                raise ValidationError(
                    f"⚠️ Le créneau du {local_dt.strftime('%d/%m/%Y à %H:%M')} "
                    f"est déjà réservé. Veuillez choisir un autre horaire."
                )
        
        super().save_model(request, obj, form, change)

    # Display helpers
    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'Email'

    def get_full_name(self, obj):
        return obj.user.get_full_name()
    get_full_name.short_description = 'Nom complet'
    
    def get_appointment_status(self, obj):
        """Display appointment status with emoji"""
        status_map = {
            'not_scheduled': '📅',
            'scheduled': '📝',
            'confirmed': '✅',
            'completed': '🎯',
            'cancelled': '❌',
            'no_show': '👻',
        }
        emoji = status_map.get(obj.appointment_status, '📅')
        return f"{emoji} {obj.get_appointment_status_display()}"
    get_appointment_status.short_description = 'RDV'