import json
import pytz
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from accounts.models import InvestorProfile
from django.utils import timezone

class AdminDashboardConsumer(AsyncWebsocketConsumer):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.admin_timezone = "UTC"

    async def connect(self):
        self.room_group_name = "admin_dashboard"
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)

            if data.get("type") == "set_timezone":
                tz_str = data.get("timezone", "UTC")
                try:
                    pytz.timezone(tz_str)
                    self.admin_timezone = tz_str
                    await self.send(json.dumps({
                        "type": "timezone_updated",
                        "timezone": self.admin_timezone,
                        "message": f"Timezone updated: {self.admin_timezone}"
                    }))
                    await self.send_initial_data()
                except pytz.exceptions.UnknownTimeZoneError:
                    await self.send(json.dumps({
                        "type": "error",
                        "message": f"Invalid timezone: {tz_str}"
                    }))

            if data.get("type") == "get_initial_data":
                await self.send_initial_data()
                
            if data.get("type") == "get_stats":
                stats = await self.get_dashboard_stats()
                await self.send(json.dumps({
                    "type": "stats_update",
                    "stats": stats,
                    "total_investors": stats["total_investors"]
                }))
                
        except json.JSONDecodeError:
            pass

    async def send_initial_data(self):
        stats = await self.get_dashboard_stats()
        recent = await self.get_recent_investors()
        await self.send(json.dumps({
            "type": "initial_data",
            "stats": stats,
            "total_investors": stats["total_investors"],
            "recent_investors": recent
        }))

    async def new_investor_notification(self, event):
        # Convert UTC time to admin's timezone
        if "investor" in event and "timestamp_utc" in event["investor"]:
            try:
                import datetime
                utc_time = datetime.datetime.fromisoformat(event["investor"]["timestamp_utc"])
                iso_time, formatted_time, tz_display = self.convert_utc_to_display(utc_time)
                event["investor"]["created_at"] = iso_time           # ISO for JavaScript
                event["investor"]["formatted_date"] = formatted_time # Formatted for display
                event["investor"]["timestamp"] = iso_time            # ISO for JavaScript
                event["investor"]["timezone"] = tz_display
            except Exception as e:
                print(f"❌ Error converting notification time: {e}")

        # Add current total count
        stats = await self.get_dashboard_stats()
        event["total_investors"] = stats["total_investors"]
        event["admin_timezone"] = self.admin_timezone
        
        await self.send(json.dumps(event))

    @database_sync_to_async
    def get_dashboard_stats(self):
        total = InvestorProfile.objects.count()
        today = timezone.now().date()
        today_count = InvestorProfile.objects.filter(created_at__date=today).count()
        return {
            "total_investors": total,
            "today_investors": today_count,
            "updated_at": timezone.now().isoformat(),
            "server_timezone": "UTC",
        }

    @database_sync_to_async
    def get_recent_investors(self, limit=5):
        investors = InvestorProfile.objects.select_related("user").order_by("-created_at")[:limit]
        result = []
        for inv in investors:
            iso_time, formatted_time, tz_display = self.convert_utc_to_display(inv.created_at)
            result.append({
                "id": inv.id,
                "name": inv.user.get_full_name() or inv.user.email.split("@")[0],
                "email": inv.user.email,
                "country": inv.country,
                "budget": inv.get_budget_display(),
                "status": inv.get_status_display(),
                "status_raw": inv.status,
                "created_at": iso_time,           # ISO format for JavaScript
                "formatted_date": formatted_time, # Formatted date for display
                "timestamp": iso_time,            # ISO format
                "timezone": tz_display,
                "profile_url": f"/admin/accounts/investorprofile/{inv.id}/change/"
            })
        return result

    def convert_utc_to_display(self, utc_time):
        try:
            tz = pytz.timezone(self.admin_timezone)
            local_time = utc_time.astimezone(tz)
            
            # 1. ISO format for JavaScript parsing
            iso_time = local_time.isoformat()
            
            # 2. Formatted for display
            formatted_time = local_time.strftime("%d/%m/%Y %H:%M")
            
            tz_name = self.admin_timezone.split("/")[-1].replace("_", " ")
            return iso_time, formatted_time, tz_name
        except Exception:
            iso_time = utc_time.isoformat()
            formatted_time = utc_time.strftime("%d/%m/%Y %H:%M")
            return iso_time, formatted_time, "UTC"