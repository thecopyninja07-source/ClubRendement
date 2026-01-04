"""
WebSocket consumers for investor connections.
"""

import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import InvestorProfile


class InvestorConsumer(AsyncWebsocketConsumer):
    """WebSocket for public investor count display (landing page)"""
    
    async def connect(self):
        # Public WebSocket - no authentication required
        self.room_group_name = 'public_investor_updates'
        
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        # Send current investor count
        count = await self.get_investor_count()
        await self.send(text_data=json.dumps({
            'type': 'count_update',
            'count': count,
            'message': f'Actuellement {count} investisseurs dans le club'
        }))
    
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        """Handle messages from client"""
        pass
    
    async def investor_count_updated(self, event):
        """Send updated count to all public clients"""
        await self.send(text_data=json.dumps(event))
    
    @database_sync_to_async
    def get_investor_count(self):
        """Get total investor count"""
        return InvestorProfile.objects.count()