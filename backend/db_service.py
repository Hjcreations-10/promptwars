import asyncio
from datetime import datetime
from models import ZoneStatus

# Mock Firestore
class DBService:
    def __init__(self):
        self.zones = {} # zone_id -> ZoneStatus dict
        # Initialize some default zones
        for zone in ["North Gate", "South Gate", "East Wing", "West Wing", "VIP Lounge"]:
            self.zones[zone] = ZoneStatus(
                zone_id=zone,
                density_count=0,
                avg_heart_rate=0.0,
                risk_score=0.0,
                status="NORMAL",
                recommendations=["Status Normal. No action required."]
            )

    async def update_zone_status(self, zone_status: ZoneStatus):
        self.zones[zone_status.zone_id] = zone_status
        # In a real app, this would be:
        # db.collection("zones").document(zone_status.zone_id).set(zone_status.model_dump())

    async def get_all_zones(self):
        return list(self.zones.values())

db = DBService()
