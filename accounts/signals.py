"""
Signals for investor-related events.
"""

from django.db.models.signals import post_save
from django.dispatch import receiver
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from .models import InvestorProfile


@receiver(post_save, sender=InvestorProfile)
def update_public_investor_count(sender, instance, created, **kwargs):
    """
    Update public investor count on landing page when new investor registers.
    """
    if created:
        channel_layer = get_channel_layer()
        total_count = InvestorProfile.objects.count()
        
        async_to_sync(channel_layer.group_send)(
            'public_investor_updates',
            {
                'type': 'investor_count_updated',
                'count': total_count,
                'message': f'Nouveau total: {total_count} investisseurs'
            }
        )