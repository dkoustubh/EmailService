import smtplib
from email.mime.text import MIMEText
from loguru import logger

class LocalEmailClient:
    def __init__(self, server_ip, port=25, sender="alert@local"):
        self.server_ip = server_ip
        self.port = port
        self.sender = sender

    def send_email(self, recipients, subject, body):
        try:
            logger.info(f"Connecting to Local SMTP {self.server_ip}:{self.port}...")
            
            msg = MIMEText(body)
            msg['Subject'] = subject
            msg['From'] = self.sender
            msg['To'] = ", ".join(recipients)

            # Connect to local SMTP server (No TLS/Auth assumed for internal relays, or add if needed)
            with smtplib.SMTP(self.server_ip, self.port) as server:
                server.sendmail(self.sender, recipients, msg.as_string())
            
            logger.success(f"Local email sent to {len(recipients)} recipients.")
            return True
        except Exception as e:
            logger.error(f"Failed to send local email: {e}")
            return False
