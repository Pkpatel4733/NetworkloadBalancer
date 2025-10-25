import scapy.all as scapy
from scapy.all import sniff
import smtplib
from email.mime.text import MIMEText
from collections import defaultdict
import time

# Network Configuration
INTERFACE = "Wi-Fi"  # Change to your actual network interface
DDoS_THRESHOLD = 100  # Requests per second threshold
REQUEST_LOG = defaultdict(int)

# Email Configuration
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_SENDER = "your_email@gmail.com"  # Change to your Gmail
EMAIL_PASSWORD = "your_app_password"  # Use Google App Password
EMAIL_RECEIVER = "receiver_email@gmail.com"  # Change to recipient

# Function to Send Email Alerts
def send_email_alert(subject, message):
    try:
        msg = MIMEText(message)
        msg["From"] = EMAIL_SENDER
        msg["To"] = EMAIL_RECEIVER
        msg["Subject"] = subject

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        server.sendmail(EMAIL_SENDER, EMAIL_RECEIVER, msg.as_string())
        server.quit()
        print("[+] Email Alert Sent Successfully!")
    except Exception as e:
        print(f"[-] Failed to Send Email: {e}")

# Function to Process Captured Packets
def analyze_packet(packet):
    if packet.haslayer(scapy.IP):  
        ip_src = packet[scapy.IP].src
        ip_dst = packet[scapy.IP].dst
        proto = packet[scapy.IP].proto
        packet_size = len(packet)
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())

        # Determine protocol type
        protocol_name = {1: "ICMP", 6: "TCP", 17: "UDP"}.get(proto, "Other")

        # TCP/UDP Details
        sport, dport, flags = "-", "-", "-"
        if packet.haslayer(scapy.TCP):
            sport = packet[scapy.TCP].sport
            dport = packet[scapy.TCP].dport
            flags = packet[scapy.TCP].flags
        elif packet.haslayer(scapy.UDP):
            sport = packet[scapy.UDP].sport
            dport = packet[scapy.UDP].dport

        # Payload Extraction
        payload = packet[scapy.Raw].load.decode(errors='ignore') if packet.haslayer(scapy.Raw) else "No Payload"

        # Print Full Packet Info
        print(f"""
        📡 New Packet Captured!
        ─────────────────────────────────────────
        🕒 Timestamp: {timestamp}
        📍 Source IP: {ip_src} → Destination IP: {ip_dst}
        🔄 Protocol: {protocol_name} (ID: {proto})
        🎯 Source Port: {sport} | Destination Port: {dport}
        📏 Packet Size: {packet_size} bytes
        🚩 Flags: {flags}
        📨 Payload: {payload[:500]}  # Show first 500 characters of payload
        ─────────────────────────────────────────
        """)

        # DDoS Detection (Rate-Limiting Check)
        REQUEST_LOG[ip_src] += 1
        if REQUEST_LOG[ip_src] > DDoS_THRESHOLD:
            alert_message = f"🚨 Possible DDoS Attack Detected!\nSource IP: {ip_src}\nRequests: {REQUEST_LOG[ip_src]}"
            send_email_alert("🚨 DDoS Alert!", alert_message)

# Start Packet Sniffing (Captures Everything Without Filters)
print("[+] Starting High-Speed Full Packet Capture...")
sniff(iface=INTERFACE, prn=lambda x: analyze_packet(x), store=0)
