from email.mime.text import MIMEText
from collections import defaultdict
from scapy.all import sniff, TCP, IP, Raw
import pyshark
import time
import smtplib
import asyncio
import websockets
import json

# Configuration settings
INTERFACE = "Wi-Fi"  # Change based on your network interface
DDoS_THRESHOLD = 100  # Requests per second (DDoS detection)
REQUEST_LOG = defaultdict(int)  # Stores request counts for DDoS detection

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_ADDRESS = "networktestresiver2025@gmail.com"
EMAIL_PASSWORD = "gndx zygf kege hmmx"

# WebSocket clients list
clients = set()

async def send_to_dashboard(data):
    """Sends packet data to the WebSocket clients (frontend)."""
    if clients:
        msg = json.dumps(data)
        await asyncio.wait([client.send(msg) for client in clients])

def send_email(subject, body):
    """Sends email alerts when threats are detected."""
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = "sarkaarr2022@gmail.com"

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.sendmail(EMAIL_ADDRESS, msg.as_string())
        server.quit()
        print(f"✅ Email sent: {subject}")
    except Exception as e:
        print(f"❌ Email Error: {e}")

def detect_ddos(ip):
    """Detects DDoS attacks based on excessive requests per second."""
    REQUEST_LOG[ip] += 1
    if REQUEST_LOG[ip] > DDoS_THRESHOLD:
        print(f"⚠️ Potential DDoS Attack from {ip}!")
        send_email("🚨 DDoS Attack Alert!", f"A potential DDoS attack detected from IP: {ip}")

def analyze_packet(packet):
    """Processes each captured packet and sends it to the dashboard."""
    if packet.haslayer(IP) and packet.haslayer(TCP):
        ip_src = packet[IP].src
        ip_dst = packet[IP].dst
        dport = packet[TCP].dport
        sport = packet[TCP].sport
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())

        # Extract HTTP Data
        payload_data = ""
        if packet.haslayer(Raw):
            payload = packet[Raw].load.decode(errors='ignore')
            if "GET" in payload or "POST" in payload:
                payload_data = payload[:100]  # Print first 100 chars
                detect_ddos(ip_src)  # Check for DDoS patterns

        # Send packet data to dashboard
        packet_data = {
            "timestamp": timestamp,
            "source": ip_src,
            "destination": ip_dst,
            "protocol": "TCP",
            "length": len(packet),
        }
        asyncio.run(send_to_dashboard(packet_data))

def capture_http_traffic():
    """Captures HTTP traffic and filters GET and POST requests."""
    print("🔍 Capturing HTTP Traffic (GET & POST requests)...")
    sniff(filter="tcp port 80 or tcp port 443", prn=analyze_packet, store=0, iface=INTERFACE)

async def websocket_handler(websocket, path):
    """Handles WebSocket connections."""
    clients.add(websocket)
    try:
        async for message in websocket:
            pass
    finally:
        clients.remove(websocket)

def analyze_encrypted_traffic():
    """Monitors encrypted traffic (TLS, VPN, Tor)."""
    capture = pyshark.LiveCapture(interface=INTERFACE, display_filter="tls")
    print("🔍 Monitoring Encrypted Traffic...")

    for packet in capture.sniff_continuously():
        try:
            tls_info = packet.tls.handshake_ciphersuite
            print(f"🔒 Encrypted Traffic from {packet.ip.src} using {tls_info}")
            send_email("🚨 Suspicious Encrypted Traffic!", f"Encrypted Traffic Detected from {packet.ip.src} using {tls_info}")
        except AttributeError:
            continue

async def main():
    """Starts WebSocket server and packet sniffing."""
    websocket_server = await websockets.serve(websocket_handler, "localhost", 8765)
    print("✅ WebSocket Server Running on ws://localhost:8765")

    # Run packet capture in a separate thread
    loop = asyncio.get_event_loop()
    loop.run_in_executor(None, capture_http_traffic)

    await websocket_server.wait_closed()

# Start the WebSocket server
asyncio.run(main())
