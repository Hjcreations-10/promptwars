import asyncio
import random
import time
import uuid
import httpx

import os

API_URL = os.environ.get("API_URL", "http://localhost:8000")
ZONES = ["North Gate", "South Gate", "East Wing", "West Wing", "VIP Lounge"]

async def simulate_zone_traffic(client: httpx.AsyncClient, zone_id: str, is_anomaly_zone: bool):
    """Generates synthetic wearable data and crowd density for a zone."""
    
    density = random.randint(50, 200)
    
    while True:
        # If anomaly zone, gradually increase density and heart rates to simulate a surge
        if is_anomaly_zone:
            density = min(600, density + random.randint(10, 50))
            base_hr = 110 + random.randint(0, 30) # High HR indicating distress/panic
        else:
            density = max(50, min(300, density + random.randint(-10, 10)))
            base_hr = 70 + random.randint(0, 20) # Normal HR
            
        # Update density
        await client.post(f"{API_URL}/update_density", params={"zone_id": zone_id, "count": density})
        
        # Generate telemetry for a sample of the crowd
        sample_size = min(50, density)
        telemetry_batch = []
        
        for _ in range(sample_size):
            telemetry_batch.append({
                "band_id": str(uuid.uuid4())[:8],
                "zone_id": zone_id,
                "heart_rate": base_hr + random.randint(-5, 5),
                "blood_pressure_systolic": 120 + random.randint(-10, 20),
                "blood_pressure_diastolic": 80 + random.randint(-5, 10)
            })
            
        # Send telemetry
        try:
            response = await client.post(f"{API_URL}/ingest", json=telemetry_batch)
            print(f"[{zone_id}] Sent {len(telemetry_batch)} records. Status: {response.status_code}")
        except Exception as e:
            print(f"[{zone_id}] Failed to send data: {e}")
            
        await asyncio.sleep(2) # Send data every 2 seconds

async def main():
    print("Starting GhostSignal AI Simulator...")
    # Choose one zone to experience a "Ghost Signal" surge
    anomaly_zone = random.choice(ZONES)
    print(f"*** ANOMALY ZONE SELECTED: {anomaly_zone} ***")
    
    async with httpx.AsyncClient() as client:
        tasks = []
        for zone in ZONES:
            is_anomaly = (zone == anomaly_zone)
            tasks.append(simulate_zone_traffic(client, zone, is_anomaly))
            
        await asyncio.gather(*tasks)

import threading
from http.server import HTTPServer, BaseHTTPRequestHandler

class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

def run_health_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), HealthCheckHandler)
    server.serve_forever()

if __name__ == "__main__":
    threading.Thread(target=run_health_server, daemon=True).start()
    asyncio.run(main())
