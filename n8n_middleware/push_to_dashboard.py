
import asyncio
import websockets
import json
import sys

async def push_data_to_dashboard(data):
    uri = "ws://localhost:8765"
    async with websockets.connect(uri) as websocket:
        await websocket.send(json.dumps(data))
        print("Data sent to Omniverse Dashboard.")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        json_data = json.loads(sys.argv[1])
    else:
        json_data = {"machines": []}
    asyncio.run(push_data_to_dashboard(json_data))
