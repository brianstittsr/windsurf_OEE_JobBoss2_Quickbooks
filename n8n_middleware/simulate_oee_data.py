
import asyncio
import websockets
import json
import random
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(filename='n8n_middleware/oee_simulator.log', level=logging.INFO,
                    format='%(asctime)s %(levelname)s: %(message)s')

async def simulate_oee_data():
    uri = "ws://localhost:8766"  # WebSocket server where Omniverse extension listens
    async with websockets.connect(uri) as websocket:
        while True:
            data = {
                "machines": [
                    {
                        "name": "Okuma MU-5000V",
                        "type": "5-Axis Mill",
                        "oee": round(random.uniform(60, 95), 1),
                        "job": f"JB-{random.randint(1000, 9999)}",
                        "revenue": round(random.uniform(5000, 50000), 2),
                        "thumbnail": "thumbnails/okuma_mu5000v.png"
                    },
                    {
                        "name": "Okuma Genos L300",
                        "type": "4-Axis Lathe",
                        "oee": round(random.uniform(60, 95), 1),
                        "job": f"JB-{random.randint(1000, 9999)}",
                        "revenue": round(random.uniform(5000, 50000), 2),
                        "thumbnail": "thumbnails/okuma_genos_l300.png"
                    },
                    {
                        "name": "Doosan DVF 5000",
                        "type": "5-Axis Mill",
                        "oee": round(random.uniform(60, 95), 1),
                        "job": f"JB-{random.randint(1000, 9999)}",
                        "revenue": round(random.uniform(5000, 50000), 2),
                        "thumbnail": "thumbnails/doosan_dvf_5000.png"
                    },
                    {
                        "name": "Doosan Puma 4100",
                        "type": "4-Axis Lathe",
                        "oee": round(random.uniform(60, 95), 1),
                        "job": f"JB-{random.randint(1000, 9999)}",
                        "revenue": round(random.uniform(5000, 50000), 2),
                        "thumbnail": "thumbnails/doosan_puma_4100.png"
                    }
                ]
            }
            await websocket.send(json.dumps(data))
            logging.info(f"Sent OEE update: {json.dumps(data)}")
            await asyncio.sleep(5)  # Send updates every 5 seconds

asyncio.run(simulate_oee_data())
