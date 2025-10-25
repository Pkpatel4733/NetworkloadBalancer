import scapy.all as scapy
from scapy.all import sniff
import smtplib
from email.mime.text import MIMEText
import pandas as pd
import time
from flask import Flask
import dash
from dash import dcc, html, dash_table
from dash.dependencies import Input, Output
import threading
from collections import defaultdict

# SMTP Email Configuration
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_SENDER = "networktestresiver2025@gmail.com"  # Replace with your Gmail
EMAIL_PASSWORD = "gndx zygf kege hmmx" # Use an App Password
EMAIL_RECEIVER = "sarkaarr2022@gmail.com"  # Replace with the recipient

# Network Configuration
INTERFACE = "Wi-Fi"  # Change to your network interface

# Packet Storage & DDoS Detection
packet_data = []
request_count = defaultdict(int)
DDoS_THRESHOLD = 100  # Requests per second threshold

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
        print(f"[-] Email Sending Failed: {e}")

# Function to Capture Packets & Detect Threats
def analyze_packet(packet):
    global packet_data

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
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())

        # Store Packet Data
        packet_info = {
            "Timestamp": timestamp,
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

        # DDoS Detection (Check if an IP is making too many requests)
        request_count[ip_src] += 1
        if request_count[ip_src] > DDoS_THRESHOLD:
            alert_message = f"🚨 DDoS Attack Detected from {ip_src}! Over {DDoS_THRESHOLD} requests detected."
            print(alert_message)
            send_email_alert("🚨 DDoS Alert!", alert_message)

        # Send Email for Suspicious Packets (Example: TCP Port 80/443 with High Packet Size)
        if packet_size > 1000 and proto in ["TCP", "UDP"]:
            alert_message = f"⚠️ Suspicious Packet Detected:\nSource IP: {ip_src}\nDestination IP: {ip_dst}\nSize: {packet_size} bytes\nProtocol: {proto}"
            print(alert_message)
            send_email_alert("⚠️ Suspicious Packet Alert!", alert_message)

# Function to Start Sniffing in Background
def start_sniffing():
    print("[+] Starting Packet Capture...")
    sniff(iface=INTERFACE, prn=analyze_packet, store=0)

# Run Sniffing in a Separate Thread
sniff_thread = threading.Thread(target=start_sniffing, daemon=True)
sniff_thread.start()

# Dash Web Dashboard
app = Flask(__name__)
dash_app = dash.Dash(__name__, server=app, routes_pathname_prefix="/dashboard/")

# Dash Layout
dash_app.layout = html.Div(children=[
    html.H1("📡 Network Packet Capture Dashboard", style={'textAlign': 'center'}),
    dcc.Interval(id='interval', interval=2000, n_intervals=0),  # Auto-refresh every 2s
    dash_table.DataTable(
        id='packet-table',
        columns=[{"name": i, "id": i} for i in ["Timestamp", "Source IP", "Destination IP", "Protocol", "Source Port", "Destination Port", "Packet Size"]],
        style_table={'overflowX': 'auto'},
        style_header={'backgroundColor': 'black', 'color': 'white', 'fontWeight': 'bold'},
        style_cell={'textAlign': 'left'}
    )
])

# Dash Callback to Update Table
@dash_app.callback(
    Output('packet-table', 'data'),
    Input('interval', 'n_intervals')
)
def update_table(n):
    return packet_data

# Run Flask App
if __name__ == "__main__":
    app.run(debug=True, port=8050, host="0.0.0.0")
