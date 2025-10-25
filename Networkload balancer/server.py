import asyncio
import websockets
import json
import datetime

# Function to send network traffic data
async def send_data(websocket, path):
    while True:
        # Simulated traffic data
        traffic_data = {
            "traffic": [
                {
                    "timestamp": str(datetime.datetime.now()),
                    "src_ip": "192.168.1.10",
                    "dest_ip": "192.168.1.20",
                    "protocol": "TCP",
                    "payload": "Example GET /index.html"
                }
            ],
            "alerts": [
                {
                    "timestamp": str(datetime.datetime.now()),
                    "type": "DDoS Attack Detected",
                    "src_ip": "192.168.1.30",
                    "dest_ip": "192.168.1.40"
                }
            ]
        }

        # Send data to WebSocket client
        await websocket.send(json.dumps(traffic_data))
        print("✅ Sent Data:", json.dumps(traffic_data))

        # Wait before sending the next update
        await asyncio.sleep(2)

# Start WebSocket server on ws://localhost:8765
start_server = websockets.serve(send_data, "localhost", 8765)

print("🚀 WebSocket Server Running on ws://localhost:8765/")
asyncio.get_event_loop().run_until_complete(start_server)
asyncio.get_event_loop().run_forever()
