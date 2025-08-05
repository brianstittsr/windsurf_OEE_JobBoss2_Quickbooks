import asyncio
import websockets
import json
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s: %(message)s',
    handlers=[
        logging.FileHandler("websocket_server.log"),
        logging.StreamHandler()
    ]
)

# Store received messages
received_messages = []

async def echo_server(websocket):
    """
    Simple WebSocket server that logs and echoes back any messages received
    """
    client_id = id(websocket)
    logging.info(f"Client {client_id} connected")
    
    try:
        async for message in websocket:
            try:
                # Parse the JSON message
                data = json.loads(message)
                logging.info(f"Received data from client {client_id}: {json.dumps(data, indent=2)}")
                
                # Store the message
                received_messages.append({
                    "timestamp": datetime.now().isoformat(),
                    "data": data
                })
                
                # Echo the message back
                await websocket.send(message)
                logging.info(f"Echoed data back to client {client_id}")
                
                # Print summary of machine data
                if "machines" in data:
                    logging.info(f"Received data for {len(data['machines'])} machines:")
                    for machine in data["machines"]:
                        logging.info(f"  - {machine['name']}: OEE={machine['oee']}%, Job={machine['job']}, Revenue=${machine['revenue']}")
                
            except json.JSONDecodeError:
                logging.error(f"Received invalid JSON from client {client_id}: {message}")
                await websocket.send(json.dumps({"error": "Invalid JSON"}))
    except websockets.exceptions.ConnectionClosed:
        logging.info(f"Client {client_id} disconnected")

async def main():
    server = await websockets.serve(echo_server, "localhost", 8765)
    logging.info("WebSocket server started at ws://localhost:8765")
    await server.wait_closed()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logging.info("Server stopped by user")
        # Save received messages to a file
        if received_messages:
            with open("received_messages.json", "w") as f:
                json.dump(received_messages, f, indent=2)
            logging.info(f"Saved {len(received_messages)} received messages to received_messages.json")
