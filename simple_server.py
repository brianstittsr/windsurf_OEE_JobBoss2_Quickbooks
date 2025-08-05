import asyncio
import websockets
import json
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s: %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)

# Simple handler for WebSocket connections
async def handler(websocket):
    logging.info(f"Client connected: {websocket.remote_address}")
    try:
        async for message in websocket:
            try:
                data = json.loads(message)
                logging.info(f"Received data: {json.dumps(data, indent=2)}")
                
                # Print summary of machine data
                if "machines" in data:
                    logging.info(f"Received data for {len(data['machines'])} machines:")
                    for machine in data["machines"]:
                        logging.info(f"  - {machine['name']}: OEE={machine['oee']}%, Job={machine['job']}, Revenue=${machine['revenue']}")
                
                # Echo the message back
                await websocket.send(message)
                logging.info("Echoed data back to client")
            except json.JSONDecodeError:
                logging.error(f"Received invalid JSON: {message}")
    except websockets.exceptions.ConnectionClosed as e:
        logging.info(f"Connection closed: {e}")

async def main():
    # Start the WebSocket server
    async with websockets.serve(handler, "localhost", 8766):
        logging.info("WebSocket server started at ws://localhost:8766")
        # Keep the server running indefinitely
        await asyncio.Future()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logging.info("Server stopped by user")
