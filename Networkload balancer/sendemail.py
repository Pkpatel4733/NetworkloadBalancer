# import smtplib

# SMTP_SERVER = "smtp.gmail.com"
# SMTP_PORT = 587
# EMAIL_ADDRESS = "networktestresiver2025@gmail.com"
# EMAIL_PASSWORD = "gndx zygf kege hmmx"  # Use the generated App Password

# try:
#     server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
#     server.starttls()
#     server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
#     print("✅ Gmail SMTP Authentication Successful!")
#     server.quit()
# except Exception as e:
#     print(f"❌ Error: {e}")


import smtplib
from email.mime.text import MIMEText

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_ADDRESS = "networktestresiver2025@gmail.com"
EMAIL_PASSWORD = "gndx zygf kege hmmx"

def send_email(to_email, subject, body):
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = to_email

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.sendmail(EMAIL_ADDRESS, to_email, msg.as_string())
        server.quit()
        print(f"✅ Email sent to {to_email} successfully!")
    except Exception as e:
        print(f"❌ Error: {e}")

# Test sending an email
send_email("sarkaarr2022@gmail.com", "Test Email", "Hello, this is a test email from your tool!")


# import pyshark

# def capture_packets():
#     # Set the correct TShark path
#     capture = pyshark.LiveCapture(interface="Wi-Fi", tshark_path="C:\\Program Files\\Wireshark\\tshark.exe")
    
#     for packet in capture.sniff_continuously():
#         print(packet)
