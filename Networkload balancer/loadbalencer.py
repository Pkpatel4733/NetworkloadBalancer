# streamlit run loadbalencer.py
import scapy.all as scapy
from scapy.all import sniff
import smtplib
from email.mime.text import MIMEText
import pandas as pd
import time
import streamlit as st
import threading
from collections import defaultdict


# SMTP Email Configuration
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_SENDER = "networktestresiver2025@gmail.com" 
EMAIL_PASSWORD = "gndx zygf kege hmmx" 
EMAIL_RECEIVER = "sarkaarr2022@gmail.com" 
# Network Configuration
INTERFACE = "Wi-Fi" 

packet_data = []
request_count = defaultdict(list)

# DDoS Detection Settings
DDoS_THRESHOLD = 100  # Max requests per time window
DDoS_TIME_WINDOW = 10  # Time window in seconds
SUSPICIOUS_PACKET_SIZE = 1500  # Threshold for suspicious packet detection


# Function to Send Email Alerts
def send_email(subject, body):
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = EMAIL_SENDER
    msg["To"] = EMAIL_RECEIVER

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        server.sendmail(EMAIL_SENDER, EMAIL_RECEIVER, msg.as_string())
        server.quit()
        print(f"✅ Email sent to {EMAIL_RECEIVER} successfully!")
    except Exception as e:
        print(f"❌ Error: {e}")


# Function to Capture Packets & Detect Threats
def analyze_packet(packet):
    global packet_data, request_count

    if packet.haslayer(scapy.IP):
        ip_src = packet[scapy.IP].src
        ip_dst = packet[scapy.IP].dst
        proto = {1: "ICMP", 6: "TCP", 17: "UDP"}.get(packet[scapy.IP].proto, "Other")
        sport, dport = "-", "-"

        if packet.haslayer(scapy.TCP):
            sport, dport = packet[scapy.TCP].sport, packet[scapy.TCP].dport
        elif packet.haslayer(scapy.UDP):
            sport, dport = packet[scapy.UDP].sport, packet[scapy.UDP].dport

        packet_size = len(packet)
        timestamp = time.time()

        # Store Packet Data
        packet_info = {
            "Timestamp": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(timestamp)),
            "Source IP": ip_src,
            "Destination IP": ip_dst,
            "Protocol": proto,
            "Source Port": sport,
            "Destination Port": dport,
            "Packet Size": packet_size
        }

        packet_data.append(packet_info)
        if len(packet_data) > 500:
            packet_data.pop(0)

        # DDoS Detection (Check if an IP is making too many requests within a time window)
        request_count[ip_src].append(timestamp)

        # Remove outdated timestamps from the count
        valid_requests = [t for t in request_count[ip_src] if timestamp - t < DDoS_TIME_WINDOW]
        request_count[ip_src] = valid_requests

        if len(valid_requests) >= DDoS_THRESHOLD:
            alert_message = f"🚨 DDoS Attack Detected!\nIP: {ip_src}\nRequests: {len(valid_requests)} in {DDoS_TIME_WINDOW} sec."
            print(alert_message)
            send_email("🚨 DDoS Alert!", alert_message)

        # Suspicious Packet Detection
        if packet_size > SUSPICIOUS_PACKET_SIZE:
            alert_message = f"⚠️ Suspicious Packet Alert!\nIP: {ip_src} → {ip_dst}\nSize: {packet_size} bytes\nProtocol: {proto}"
            print(alert_message)
            send_email("⚠️ Suspicious Packet Alert!", alert_message)


# Function to Start Sniffing in Background
def start_sniffing():
    print("[+] Starting Packet Capture...")
    sniff(iface=INTERFACE, prn=analyze_packet, store=0, filter="ip or ip6 or arp", count=0)


# Run Sniffing in a Separate Thread
sniff_thread = threading.Thread(target=start_sniffing, daemon=True)
sniff_thread.start()

# Streamlit Web Dashboard
st.title("📡 Network Packet Capture Dashboard")

# Initialize Session State in Streamlit (This runs in the main thread)
if "packet_data" not in st.session_state:
    st.session_state.packet_data = []
if "request_count" not in st.session_state:
    st.session_state.request_count = defaultdict(list)

# Live Data Display
packet_display = st.empty()  
alert_display = st.empty() 

while True:
    # Update session state from global variables
    st.session_state.packet_data = packet_data
    st.session_state.request_count = request_count

    # Convert the packet data to a DataFrame for display
    packet_df = pd.DataFrame(st.session_state.packet_data[-500:])  

    # Update the displayed packet data without refreshing the entire page
    packet_display.dataframe(packet_df, height=600, width=1800) 

    # Display DDoS Alerts Dynamically
    alert_messages = []
    for ip, timestamps in st.session_state.request_count.items():
        if len(timestamps) > DDoS_THRESHOLD:
            alert_messages.append(f"🚨 DDoS Attack Detected from {ip}! Requests: {len(timestamps)} in {DDoS_TIME_WINDOW} sec.")

    # Update the alert section
    if alert_messages:
        alert_display.error("\n".join(alert_messages))
    else:
        alert_display.write("✅ No DDoS alerts detected.")

    time.sleep(1)  # Update every second
