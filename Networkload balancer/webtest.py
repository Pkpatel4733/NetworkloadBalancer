import asyncio
import websockets

async def websocket_client():
    async with websockets.connect("ws://localhost:8765") as websocket:
        await websocket.send("Hello Server!")
        response = await websocket.recv()
        print(f"Server Response: {response}")

asyncio.run(websocket_client())
