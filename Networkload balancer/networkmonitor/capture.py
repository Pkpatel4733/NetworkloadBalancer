from scapy.all import sniff, TCP, IP, Raw
from detect_ddos import detect_ddos
import json
import asyncio
import websockets
import time

INTERFACE = "Wi-Fi"  

# Store captured traffic
captured_traffic = []

async def send_to_websocket(data):
    """Sends packet data to the WebSocket server"""
    async with websockets.connect("ws://localhost:8765") as websocket:
        await websocket.send(json.dumps(data))

def analyze_packet(packet):
    """Processes each captured packet."""
    if packet.haslayer(IP) and packet.haslayer(TCP):
        ip_src = packet[IP].src
        ip_dst = packet[IP].dst
        dport = packet[TCP].dport
        sport = packet[TCP].sport

        packet_data = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "src_ip": ip_src,
            "dest_ip": ip_dst,
            "protocol": "TCP",
            "payload": str(packet[Raw].load[:100]) if packet.haslayer(Raw) else "No Payload"
        }

        captured_traffic.append(packet_data)

        # Detect DDoS Attacks
        detect_ddos(ip_src)

        # Send data to WebSocket
        asyncio.run(send_to_websocket({"traffic": captured_traffic}))

def capture_http_traffic():
    """Captures HTTP/HTTPS traffic and sends data to WebSocket."""
    print("🔍 Capturing HTTP Traffic (GET & POST requests)...")
    sniff(filter="tcp port 80 or tcp port 443", prn=analyze_packet, store=0, iface=INTERFACE)

capture_http_traffic()
