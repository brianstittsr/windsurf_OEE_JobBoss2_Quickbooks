
# Sample Python script for N8N WebSocket output
# This script simulates aggregated data from JobBOSS², QuickBooks, and OEE,
# and sends it to the Omniverse Kit WebSocket listener at ws://localhost:8765

import asyncio
import websockets
import json
import random

async def send_data():
    uri = "ws://localhost:8765"
    async with websockets.connect(uri) as websocket:
        while True:
            data = {
                "machines": [
                    {
                        "name": "Okuma MU-5000V",
                        "type": "5-Axis Mill",
                        "oee": round(random.uniform(65, 95), 1),
                        "job": f"JB-{random.randint(1000, 9999)}",
                        "revenue": round(random.uniform(5000, 50000), 2),
                        "thumbnail": "thumbnails/okuma_mu5000v.png"
                    },
                    {
                        "name": "Doosan DVF 5000",
                        "type": "5-Axis Mill",
                        "oee": round(random.uniform(65, 95), 1),
                        "job": f"JB-{random.randint(1000, 9999)}",
                        "revenue": round(random.uniform(5000, 50000), 2),
                        "thumbnail": "thumbnails/doosan_dvf_5000.png"
                    }
                ]
            }
            await websocket.send(json.dumps(data))
            print(f"Sent data to Omniverse: {data}")
            await asyncio.sleep(5)  # Send updates every 5 seconds

asyncio.run(send_data())
