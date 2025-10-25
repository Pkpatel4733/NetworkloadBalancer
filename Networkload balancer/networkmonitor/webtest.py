import asyncio
import websockets

async def websocket_client():
    try:
        async with websockets.connect("ws://localhost:8765") as websocket:
            await websocket.send("Hello, Server!")  # Send a test message
            response = await websocket.recv()  # Receive a response
            print(f"Received from server: {response}")
    except (ConnectionRefusedError, websockets.exceptions.ConnectionClosedError) as e:
        print(f"Connection error: {e}")

if __name__ == "__main__":
    asyncio.run(websocket_client())  # Ensure proper event loop handling
import asyncio
import websockets

async def websocket_client():
    try:
        async with websockets.connect("ws://localhost:8765") as websocket:
            await websocket.send("Hello, Server!")  # Send a test message
            response = await websocket.recv()  # Receive a response
            print(f"Received from server: {response}")
    except (ConnectionRefusedError, websockets.exceptions.ConnectionClosedError) as e:
        print(f"Connection error: {e}")

if __name__ == "__main__":
    asyncio.run(websocket_client())  # Ensure proper event loop handling
