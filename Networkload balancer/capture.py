import scapy.all as scapy
from scapy.all import sniff
import smtplib
from email.mime.text import MIMEText
from collections import defaultdict
import time

# Network Configuration
INTERFACE = "Wi-Fi"  # Change this to your actual network interface
DDoS_THRESHOLD = 100  # Requests per second threshold
REQUEST_LOG = defaultdict(int)

# Email Configuration (Use App Password for Gmail)
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_SENDER= "networktestresiver2025@gmail.com"
EMAIL_PASSWORD = "gndx zygf kege hmmx"
EMAIL_RECEIVER = "sarkaarr2022@gmail.com"  # Change to your recipient

# Function to Send Alert Emails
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
        protocol = packet[scapy.IP].proto

        print(f"📡 Packet Captured: {ip_src} → {ip_dst} (Protocol: {protocol})")
        
        # DDoS Attack Detection
        REQUEST_LOG[ip_src] += 1
        if REQUEST_LOG[ip_src] > DDoS_THRESHOLD:
            alert_message = f"🚨 Possible DDoS Attack Detected!\nSource IP: {ip_src}\nRequests: {REQUEST_LOG[ip_src]}"
            send_email_alert("🚨 DDoS Alert!", alert_message)

# Start Packet Sniffing (Captures ALL Packets Without Filter)
print("[+] Starting High-Speed Network Packet Capture...")
sniff(iface=INTERFACE, prn=lambda x: analyze_packet(x), store=0)
