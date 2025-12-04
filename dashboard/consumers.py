# accounts/consumers.py
import json
import pytz
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from accounts.models import InvestorProfile


class AdminDashboardConsumer(AsyncWebsocketConsumer):
    """
    WebSocket for admin dashboard with timezone support.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.admin_timezone = "UTC"

    # -------------------------------------------------------------------------
    #   CONNECTION
    # -------------------------------------------------------------------------
    async def connect(self):
        print("🔄 Admin WebSocket connection attempt")

        self.room_group_name = "admin_dashboard"

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()
        print(f"✅ Admin WebSocket connected | Timezone: {self.admin_timezone}")

    async def disconnect(self, close_code):
        print(f"🔌 Admin WebSocket disconnected: {close_code}")

        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    # -------------------------------------------------------------------------
    #   RECEIVE FROM CLIENT
    # -------------------------------------------------------------------------
    async def receive(self, text_data):
        """
        Handle messages from admin dashboard.
        """
        try:
            data = json.loads(text_data)
            print(f"📨 Received from admin: {data}")

            # ---------------------------------------------------------------
            # 1) SET TIMEZONE
            # ---------------------------------------------------------------
            if data.get("type") == "set_timezone":
                timezone_str = data.get("timezone", "UTC")

                try:
                    pytz.timezone(timezone_str)  # Validate timezone
                    self.admin_timezone = timezone_str
                    print(f"🌍 Admin timezone updated: {self.admin_timezone}")

                    await self.send(text_data=json.dumps({
                        "type": "timezone_updated",
                        "timezone": self.admin_timezone,
                        "message": f"Timezone updated: {self.admin_timezone}"
                    }))

                    # Reload data with new timezone
                    await self.send_initial_data()

                except pytz.exceptions.UnknownTimeZoneError:
                    print(f"❌ Invalid timezone: {timezone_str}")
                    await self.send(text_data=json.dumps({
                        "type": "error",
                        "message": f"Invalid timezone: {timezone_str}"
                    }))

            # ---------------------------------------------------------------
            # 2) INITIAL DATA REQUEST
            # ---------------------------------------------------------------
            if data.get("type") == "get_initial_data":
                await self.send_initial_data()

        except json.JSONDecodeError:
            print("❌ Invalid JSON received")

    # -------------------------------------------------------------------------
    #   INITIAL DATA SENDER
    # -------------------------------------------------------------------------
    async def send_initial_data(self):
        """
        Sends dashboard stats + recent investors on page load.
        """
        print("📤 Sending initial dashboard data...")

        stats = await self.get_dashboard_stats()
        recent = await self.get_recent_investors()

        await self.send(text_data=json.dumps({
            "type": "initial_data",
            "stats": stats,
            "recent_investors": recent
        }))

    # -------------------------------------------------------------------------
    #   NEW INVESTOR NOTIFICATION
    # -------------------------------------------------------------------------
    async def new_investor_notification(self, event):
        """
        Called when a new investor registers.
        Converts timestamps and sends notification.
        """
        event_data: dict = event

        print(f"📢 Processing notification for: {event_data['investor']['name']}")

        try:
            if "investor" in event_data and "timestamp_utc" in event_data["investor"]:
                import datetime

                utc_time_str = event_data["investor"]["timestamp_utc"]

                if "." in utc_time_str:
                    utc_time = datetime.datetime.fromisoformat(
                        utc_time_str.replace("Z", "+00:00")
                    )
                else:
                    utc_time = datetime.datetime.fromisoformat(utc_time_str)

                display_time, tz_display = self.convert_utc_to_display(utc_time)

                event_data["investor"]["created_at"] = display_time
                event_data["investor"]["timestamp"] = display_time
                event_data["investor"]["timezone"] = tz_display

                print(f"✅ Converted {utc_time_str} → {display_time} ({self.admin_timezone})")

            event_data["admin_timezone"] = self.admin_timezone

        except Exception as e:
            print(f"❌ Error converting notification time: {e}")
            import traceback
            traceback.print_exc()

        await self.send(text_data=json.dumps(event_data))
        print(f"📨 Notification sent: {event_data['investor']['name']}")

    # -------------------------------------------------------------------------
    #   DASHBOARD STATS
    # -------------------------------------------------------------------------
    @database_sync_to_async
    def get_dashboard_stats(self):
        from django.utils import timezone

        total = InvestorProfile.objects.count()
        today = timezone.now().date()
        today_count = InvestorProfile.objects.filter(
            created_at__date=today
        ).count()

        return {
            "total_investors": total,
            "today_investors": today_count,
            "updated_at": timezone.now().isoformat(),
            "server_timezone": "UTC",
        }

    # -------------------------------------------------------------------------
    #   RECENT INVESTORS LIST
    # -------------------------------------------------------------------------
    @database_sync_to_async
    def get_recent_investors(self, limit=5):
        investors = InvestorProfile.objects.select_related("user").order_by("-created_at")[:limit]

        result = []

        for inv in investors:
            display_time, timezone_display = self.convert_utc_to_display(inv.created_at)

            result.append({
                "id": inv.id,
                "name": inv.user.get_full_name() or inv.user.email.split("@")[0],
                "email": inv.user.email,
                "country": inv.country,
                "budget": inv.get_budget_display(),
                "status": inv.get_status_display(),
                "status_raw": inv.status,
                "created_at": display_time,
                "created_at_utc": inv.created_at.strftime("%d/%m/%Y %H:%M"),
                "timezone": timezone_display,
                "profile_url": f"/admin/accounts/investorprofile/{inv.id}/change/",
            })

        return result

    # -------------------------------------------------------------------------
    #   TIMEZONE CONVERTER
    # -------------------------------------------------------------------------
    def convert_utc_to_display(self, utc_time):
        try:
            tz = pytz.timezone(self.admin_timezone)
            local_time = utc_time.astimezone(tz)  # ✅ FIXED
            formatted_time = local_time.strftime("%d/%m/%Y %H:%M")

            tz_name = self.admin_timezone.split("/")[-1].replace("_", " ")

            return formatted_time, tz_name

        except Exception as e:
            print(f"❌ Error converting timezone: {e}")
            return utc_time.strftime("%d/%m/%Y %H:%M"), "UTC"

