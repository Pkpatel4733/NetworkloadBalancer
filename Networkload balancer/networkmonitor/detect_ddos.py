# import time
# from collections import defaultdict
# from email_alerts import send_email

# DDoS_THRESHOLD = 100  
# REQUEST_LOG = defaultdict(int)  

# def detect_ddos(ip):
#     """Detects DDoS attacks based on excessive requests per second."""
#     REQUEST_LOG[ip] += 1
    
#     if REQUEST_LOG[ip] > DDoS_THRESHOLD:
#         print(f"⚠️ Potential DDoS Attack Detected from {ip}!")
#         send_email("sarkaarr2022@gmail.com", "🚨 DDoS Attack Alert!", f"A potential DDoS attack detected from IP: {ip}")

import time
from collections import defaultdict
from email_alerts import send_email

DDoS_THRESHOLD = 100  # Maximum requests per second before flagging DDoS
REQUEST_LOG = defaultdict(lambda: {"count": 0, "last_time": time.time()})

def detect_ddos(ip):
    """Detects DDoS attacks based on excessive requests per second."""
    current_time = time.time()
    if current_time - REQUEST_LOG[ip]["last_time"] >= 1:  
        REQUEST_LOG[ip] = {"count": 1, "last_time": current_time}  # Reset counter every second
    else:
        REQUEST_LOG[ip]["count"] += 1

    if REQUEST_LOG[ip]["count"] > DDoS_THRESHOLD:
        print(f"⚠️ Potential DDoS Attack Detected from {ip}!")
        send_email("sarkaarr2022@gmail.com", "🚨 DDoS Attack Alert!", f"A potential DDoS attack detected from IP: {ip}")
