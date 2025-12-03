# accounts/consumers.py
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from accounts.models import InvestorProfile

class AdminDashboardConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_group_name = 'admin_dashboard'
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()
        await self.send_initial_data()
        print("✅ Admin WebSocket connected")

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
        print(f"🔌 Admin WebSocket disconnected: {close_code}")

    async def new_investor_notification(self, event):
        await self.send(text_data=json.dumps(event))

    async def send_initial_data(self):
        stats = await self.get_dashboard_stats()
        recent_investors = await self.get_recent_investors(limit=5)
        initial_data = {
            'type': 'initial_data',
            'stats': stats,
            'recent_investors': recent_investors
        }
        await self.send(text_data=json.dumps(initial_data))

    @database_sync_to_async
    def get_dashboard_stats(self):
        from django.utils import timezone
        total = InvestorProfile.objects.count()
        today = timezone.now().date()
        today_count = InvestorProfile.objects.filter(created_at__date=today).count()
        return {
            'total_investors': total,
            'today_investors': today_count,
        }

    @database_sync_to_async
    def get_recent_investors(self, limit=5):
        investors = InvestorProfile.objects.select_related('user').order_by('-created_at')[:limit]
        result = []
        for inv in investors:
            result.append({
                'id': inv.id,
                'name': inv.user.get_full_name() or inv.user.email.split('@')[0],
                'email': inv.user.email,
                'country': inv.country,
                'budget': inv.get_budget_display(),
                'status': inv.get_status_display(),
                'status_raw': inv.status,
                'created_at': inv.created_at.strftime('%d/%m/%Y %H:%M'),
                'profile_url': f'/admin/accounts/investorprofile/{inv.id}/change/'
            })
        return result
