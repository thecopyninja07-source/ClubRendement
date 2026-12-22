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
        channel_layer = get_channel_layer()
        
        # Get total count
        total_investors = InvestorProfile.objects.count()
        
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
                'status_raw': instance.status,
                'timestamp_utc': instance.created_at.isoformat(),  # UTC time
                'profile_url': f'/admin/accounts/investorprofile/{instance.id}/change/'
            },
            'message': f'Nouvel investisseur: {instance.user.get_full_name() or instance.user.email}',
            'total_investors': total_investors,
            'server_timezone': 'UTC'
        }
        
        async_to_sync(channel_layer.group_send)(
            'admin_dashboard',
            notification_data
        )
        print(f"📢 Notification sent: {notification_data['investor']['name']}")