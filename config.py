import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # System Configuration
    CHECK_INTERVAL = 2  # Seconds between checks

    # Stacker PLC Configuration
    PLC_TYPE = os.getenv("PLC_TYPE", "MOCK") # 'MOCK' or 'MODBUS'
    PLC_IP = os.getenv("PLC_IP", "192.168.1.10")
    PLC_PORT = int(os.getenv("PLC_PORT", 502))
    PLC_MODE_REGISTER = int(os.getenv("PLC_MODE_REGISTER", 100))
    
    # Available Notification Methods (Can use multiple)
    # Set to "True" to enable
    ENABLE_AUDIO_ALERT = True          # Text-to-Speech on Server
    ENABLE_LOCAL_EMAIL = False         # Send email to internal Exchange/SMTP server
    ENABLE_GSM_SMS = False             # Use USB GSM Dongle
    
    # Audio Configuration
    AUDIO_RATE = 150 # Speed of speech
    
    # Local SMTP Configuration (For Intranet Email)
    SMTP_SERVER = os.getenv("SMTP_SERVER", "192.168.1.5") # Internal Mail Server IP
    SMTP_PORT = int(os.getenv("SMTP_PORT", 25))
    SENDER_EMAIL = "stacker-alert@factory.local"
    RECIPIENT_EMAILS = os.getenv("RECIPIENT_EMAILS", "admin@factory.local,manager@factory.local").split(",")
    
    # GSM Modem Configuration (USB Dongle)
    GSM_PORT = os.getenv("GSM_PORT", "/dev/ttyUSB0")
    GSM_BAUDRATE = int(os.getenv("GSM_BAUDRATE", 9600))
    SMS_RECIPIENTS = os.getenv("SMS_RECIPIENTS", "+919999999999").split(",")
    
    # Message Templates
    ALERT_MESSAGE = "Critical Alert: Stacker is now in MANUAL mode. Please investigate."
