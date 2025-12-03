# accounts/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from accounts.models import InvestorProfile

@receiver(post_save, sender=InvestorProfile)
def notify_admin_new_investor(sender, instance, created, **kwargs):
    if created:
        channel_layer = get_channel_layer()
        notification_data = {
            'type': 'new_investor_notification',
            'investor': {
                'id': instance.id,
                'name': instance.user.get_full_name() or instance.user.email.split('@')[0],
                'email': instance.user.email,
                'country': instance.country,
                'budget': instance.get_budget_display(),
                'status': instance.get_status_display(),
                'created_at': instance.created_at.strftime('%d/%m/%Y %H:%M'),
                'profile_url': f'/admin/accounts/investorprofile/{instance.id}/change/'
            },
            'total_investors': InvestorProfile.objects.count()
        }
        async_to_sync(channel_layer.group_send)('admin_dashboard', notification_data)
        print(f"📢 Notification sent: {instance.user.email}")
