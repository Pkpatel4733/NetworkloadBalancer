from time import sleep
import requests

# target_url = "http://127.0.0.1:5500"  # Replace with your server
target_url = "http://192.168.1.6:8501"  # Replace with your server

for i in range(500):  # Exceed the DDoS threshold (100 in script)
    try:
        response = requests.get(target_url)
        print(f"Sent request {i+1}: Status {response.status_code}")
        # sleep (0.5)
    except Exception as e:
        print(f"Request failed: {e}")
    
# from scapy.all import get_if_list
# print(get_if_list())
# from scapy.all import IFACES
# print(IFACES)
