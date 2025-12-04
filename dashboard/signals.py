# accounts/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from accounts.models import InvestorProfile

@receiver(post_save, sender=InvestorProfile)
def notify_admin_new_investor(sender, instance, created, **kwargs):
    """
    Send real-time notification to admin dashboard when a new investor registers.
    """
    if created:
        from django.utils import timezone
        channel_layer = get_channel_layer()
        
        # Préparer les données - ENVOYER TIMESTAMP ISO (UTC)
        notification_data = {
            'type': 'new_investor_notification',
            'event': 'new_investor',
            'investor': {
                'id': instance.id,
                'name': instance.user.get_full_name() or instance.user.email.split('@')[0],
                'email': instance.user.email,
                'country': instance.country,
                'budget': instance.get_budget_display(),
                'status': instance.get_status_display(),
                'status_raw': instance.status,  # AJOUTÉ pour le CSS
                # ⚠️ CHANGÉ: Envoyer timestamp ISO au lieu de date formatée
                'timestamp_utc': instance.created_at.isoformat(),  # Format ISO pour conversion
                'profile_url': f'/admin/accounts/investorprofile/{instance.id}/change/'
            },
            'message': f'Nouvel investisseur: {instance.user.get_full_name() or instance.user.email}',
            'total_investors': InvestorProfile.objects.count(),
            'server_timezone': 'UTC'
        }
        
        # Send to all connected admin dashboards
        async_to_sync(channel_layer.group_send)(
            'admin_dashboard',
            notification_data
        )
        print(f"📢 Notification sent (UTC): {notification_data['investor']['name']}")