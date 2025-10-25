# import asyncio
# import websockets
# import json

# clients = set()

# async def handle_connection(websocket, path):
#     """Handles new WebSocket connections."""
#     clients.add(websocket)
#     try:
#         while True:
#             await asyncio.sleep(2)
#     except websockets.exceptions.ConnectionClosed:
#         clients.remove(websocket)

# async def broadcast(data):
#     """Sends captured packet data to all connected WebSocket clients."""
#     if clients:
#         message = json.dumps(data)
#         await asyncio.wait([client.send(message) for client in clients])

# async def start_server():
#     """Starts the WebSocket server."""
#     server = await websockets.serve(handle_connection, "localhost", 8765)
#     print("🚀 WebSocket Server Running on ws://localhost:8765/")
#     await server.wait_closed()

# asyncio.run(start_server())
# import asyncio
# import websockets

# async def handle_connection(websocket, path):  # Include 'path' parameter
#     try:
#         async for message in websocket:
#             print(f"Received: {message}")
#             await websocket.send(f"Echo: {message}")
#     except websockets.exceptions.ConnectionClosed as e:
#         print(f"Connection closed: {e}")

# start_server = websockets.serve(handle_connection, "localhost", 8765)

# asyncio.get_event_loop().run_until_complete(start_server)
# asyncio.get_event_loop().run_forever()

# import asyncio
# import websockets

# async def handle_connection(websocket, path):
#     print("Client connected")
#     async for message in websocket:
#         print(f"Received: {message}")
#         await websocket.send(f"Echo: {message}")

# async def start_server():
#     server = await websockets.serve(handle_connection, "localhost", 8765)
#     print("WebSocket Server Started on ws://localhost:8765")
#     await server.wait_closed()

# if __name__ == "__main__":
#     asyncio.run(start_server())  # ✅ Ensures a clean event loop

import asyncio
import websockets

async def handle_connection(websocket, path):  # Ensure `path` is present
    print(f"New connection from: {websocket.remote_address}")
    async for message in websocket:
        print(f"Received: {message}")
        await websocket.send(f"Echo: {message}")

async def start_server():
    server = await websockets.serve(handle_connection, "localhost", 8765)
    print("WebSocket Server Started on ws://localhost:8765")
    await server.wait_closed()

if __name__ == "__main__":
    try:
        asyncio.run(start_server())  # ✅ Ensures a clean event loop
    except RuntimeError:
        loop = asyncio.get_event_loop()
        loop.run_until_complete(start_server())
