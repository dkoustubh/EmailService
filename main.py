import time
import sys
from loguru import logger
from config import Config
from modules.stacker_monitor import StackerMonitor

# Component Imports
# We import conditionally or just import all and use config to decide
from modules.audio_alert import AudioAlerter
from modules.local_email import LocalEmailClient
from modules.gsm_modem import SMSClient

# Setup Logging
logger.remove()
logger.add(sys.stderr, format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>")
logger.add("service.log", rotation="10 MB")

def main():
    logger.info("Starting Stacker Watchdog Service (Multi-Channel)...")
    
    # 1. Initialize Monitor
    monitor = StackerMonitor(Config)
    
    # 2. Initialize Notifiers
    audio = AudioAlerter(rate=Config.AUDIO_RATE) if Config.ENABLE_AUDIO_ALERT else None
    
    email_client = None
    if Config.ENABLE_LOCAL_EMAIL:
        email_client = LocalEmailClient(Config.SMTP_SERVER, Config.SMTP_PORT, Config.SENDER_EMAIL)
        
    sms_client = None
    if Config.ENABLE_GSM_SMS:
        sms_client = SMSClient(port=Config.GSM_PORT, baudrate=Config.GSM_BAUDRATE)
        sms_client.connect()

    monitor.connect()
    
    previous_mode = "AUTO" 
    logger.info("Service initialized. Monitoring loop started.")

    while True:
        try:
            current_mode = monitor.get_status()
            logger.debug(f"Current Stacker Mode: {current_mode}")
            
            if current_mode == "MANUAL" and previous_mode == "AUTO":
                logger.warning("DETECTED CHANGE: AUTO -> MANUAL")
                
                # --- TRIGGER ALERTS ---
                
                # 1. Audio
                if audio:
                    audio.play_alert("Attention. Critical Alert. Stacker has switched to Manual Mode.")
                    
                # 2. Local Email
                if email_client:
                    email_client.send_email(
                        Config.RECIPIENT_EMAILS, 
                        "Stacker Mode Alert - MANUAL", 
                        Config.ALERT_MESSAGE
                    )
                    
                # 3. GSM SMS
                if sms_client:
                    for number in Config.SMS_RECIPIENTS:
                        if number.strip():
                            sms_client.send_sms(number.strip(), Config.ALERT_MESSAGE)
                
            elif current_mode == "AUTO" and previous_mode == "MANUAL":
                logger.info("Stacker returned to AUTO mode.")
                if audio:
                    audio.play_alert("Stacker returned to Auto Mode.")

            previous_mode = current_mode
            
        except KeyboardInterrupt:
            logger.info("Stopping service...")
            if sms_client:
                sms_client.close()
            break
        except Exception as e:
            logger.error(f"Unexpected error in main loop: {e}")
            time.sleep(1)
            
        time.sleep(Config.CHECK_INTERVAL)

if __name__ == "__main__":
    main()
