# accounts/admin.py
from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from .models import InvestorProfile

@admin.register(InvestorProfile)
class InvestorProfileAdmin(admin.ModelAdmin):

    # ---------- LIST DISPLAY ----------
    list_display = (
        'user_email',
        'get_full_name',
        'phone',
        'country',
        'appointment_local_time',
        'created_local_time',
        'updated_local_time',
        'investment_type',
        'budget',
        'status',
        'appointment_status_display',
        'calendly_action'
    )

    # ---------- FILTERS ----------
    list_filter = (
        'country',
        'investment_type',
        'status',
        'priority',
        'created_at',
        'appointment_status'
    )

    # ---------- SEARCH ----------
    search_fields = (
        'user__email',
        'user__first_name',
        'user__last_name',
        'phone'
    )

    # ---------- READONLY FIELDS ----------
    readonly_fields = (
        'created_local_time',
        'updated_local_time',
        'appointment_scheduled_at',
        'appointment_completed_at',
        'calendly_action_display'
    )

    # ---------- FIELDSETS ----------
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
        ('📅 Rendez-vous Calendly', {
            'fields': (
                'calendly_action_display',
                'calendly_link',
                'calendly_event_id',
                'appointment_status',
                'appointment_notes',
                'appointment_scheduled_at',
                'appointment_completed_at'
            )
        }),
        ('Suivi administratif', {
            'fields': ('status', 'priority')
        }),
    )

    actions = ['generate_calendly_links']

    # ---------- SAVE MODEL ----------
    def save_model(self, request, obj, form, change):
        if obj.calendly_link and not obj.calendly_event_id:
            obj.appointment_status = 'scheduled'
            if not obj.appointment_scheduled_at:
                obj.appointment_scheduled_at = timezone.now()
        super().save_model(request, obj, form, change)

    # ---------- DISPLAY HELPERS ----------
    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'Email'

    def get_full_name(self, obj):
        return obj.user.get_full_name()
    get_full_name.short_description = 'Nom complet'

    def appointment_status_display(self, obj):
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
    appointment_status_display.short_description = 'RDV'

    # ---------- LOCAL TIME DISPLAY ----------
    def appointment_local_time(self, obj):
        if obj.appointment_scheduled_at:
            local_time = timezone.localtime(obj.appointment_scheduled_at)
            return local_time.strftime('%d/%m/%Y %H:%M')
        return "-"
    appointment_local_time.short_description = '📅 RDV (heure locale)'
    appointment_local_time.admin_order_field = 'appointment_scheduled_at'

    def created_local_time(self, obj):
        local_time = timezone.localtime(obj.created_at)
        return local_time.strftime('%d/%m/%Y %H:%M')
    created_local_time.short_description = '📝 Créé (heure locale)'
    created_local_time.admin_order_field = 'created_at'

    def updated_local_time(self, obj):
        local_time = timezone.localtime(obj.updated_at)
        return local_time.strftime('%d/%m/%Y %H:%M')
    updated_local_time.short_description = '📝 Mis à jour (heure locale)'
    updated_local_time.admin_order_field = 'updated_at'

    # ---------- CALENDLY BUTTON ----------
    def calendly_action(self, obj):
        if obj.calendly_link:
            return format_html(
                '<a href="{}" target="_blank" style="background: #006BFF; color: white; '
                'padding: 5px 10px; border-radius: 4px; text-decoration: none;">'
                '📅 Voir RDV</a>',
                obj.calendly_link
            )
        else:
            return format_html(
                '<button type="button" onclick="generateCalendlyLink({})" '
                'style="background: #E30613; color: white; padding: 5px 10px; '
                'border-radius: 4px; border: none; cursor: pointer;">'
                '➕ Créer RDV</button>',
                obj.id
            )
    calendly_action.short_description = 'Action RDV'

    def calendly_action_display(self, obj):
        if obj.calendly_link:
            return format_html('''
                <div style="padding: 15px; background: #f8f9fa; border-radius: 8px; margin-bottom: 15px;">
                    <h4 style="margin-top: 0; color: #E30613;">📅 Rendez-vous Calendly</h4>
                    <p><strong>Lien :</strong> <a href="{}" target="_blank">{}</a></p>
                    <p><strong>Statut :</strong> {}</p>
                    <p><strong>Planifié le :</strong> {}</p>
                    <a href="{}" target="_blank" style="background: #006BFF; color: white; 
                       padding: 10px 15px; border-radius: 5px; text-decoration: none; display: inline-block;">
                       🚀 Ouvrir dans Calendly
                    </a>
                </div>
            ''',
            obj.calendly_link,
            obj.calendly_link[:50] + "..." if len(obj.calendly_link) > 50 else obj.calendly_link,
            obj.get_appointment_status_display(),
            timezone.localtime(obj.appointment_scheduled_at).strftime('%d/%m/%Y %H:%M') if obj.appointment_scheduled_at else "Non planifié",
            obj.calendly_link
        )
        else:
            return format_html('''
                <div style="padding: 15px; background: #fff8e1; border-radius: 8px; margin-bottom: 15px;">
                    <h4 style="margin-top: 0; color: #ff9800;">📅 Aucun rendez-vous planifié</h4>
                    <p>Générez un lien Calendly pour cet investisseur :</p>
                    <button type="button" onclick="generateCalendlyLink({})"
                        style="background: #E30613; color: white; padding: 10px 15px; 
                        border-radius: 5px; border: none; cursor: pointer; font-size: 14px;">
                        🚀 Générer un lien Calendly
                    </button>
                    <p style="margin-top: 10px; font-size: 12px; color: #666;">
                        Un lien unique sera généré avec ses informations
                    </p>
                </div>
            ''', obj.id)
    calendly_action_display.short_description = ' '

    # ---------- ADMIN ACTION ----------
    def generate_calendly_links(self, request, queryset):
        for investor in queryset:
            if not investor.calendly_link:
                link = investor.generate_calendly_link()
                self.message_user(
                    request,
                    f"Lien Calendly généré pour {investor.user.email}: {link[:50]}..."
                )
        self.message_user(request, f"{queryset.count()} liens Calendly générés.")
    generate_calendly_links.short_description = "📅 Générer des liens Calendly"

    # ---------- MEDIA ----------
    class Media:
        js = ('admin/js/calendly.js',)
