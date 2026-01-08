import time
import serial
from loguru import logger

class SMSClient:
    def __init__(self, port, baudrate=9600, timeout=1):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.ser = None
        self.is_connected = False

    def connect(self):
        try:
            logger.info(f"Connecting to GSM Modem at {self.port}...")
            self.ser = serial.Serial(self.port, self.baudrate, timeout=self.timeout)
            time.sleep(2) # Wait for initialization
            
            # Simple check command
            self.send_at_command("AT")
            # Set to text mode
            self.send_at_command("AT+CMGF=1")
            
            self.is_connected = True
            logger.success("GSM Modem connected successfully.")
        except Exception as e:
            logger.error(f"Failed to connect to GSM Modem: {e}")
            self.is_connected = False

    def send_at_command(self, command, wait_time=1):
        if not self.ser:
            return None
        
        full_command = command + "\r"
        self.ser.write(full_command.encode())
        time.sleep(wait_time)
        response = self.ser.read_all().decode()
        logger.debug(f"Command: {command} | Response: {response.strip()}")
        return response

    def send_sms(self, phone_number, message):
        if not self.is_connected:
            self.connect()
            if not self.is_connected:
                logger.error("Cannot send SMS: Modem not connected.")
                return False

        try:
            logger.info(f"Sending SMS to {phone_number}...")
            
            # 1. Set text mode (redundant safety)
            self.send_at_command("AT+CMGF=1")
            
            # 2. Send recipient number
            self.ser.write(f'AT+CMGS="{phone_number}"\r'.encode())
            time.sleep(1)
            
            # 3. Send message body
            self.ser.write(message.encode())
            
            # 4. Send Ctrl+Z (ASCII 26) to send
            self.ser.write(bytes([26]))
            time.sleep(3)
            
            logger.success(f"SMS sent to {phone_number}")
            return True
        except Exception as e:
            logger.error(f"Error sending SMS: {e}")
            return False

    def close(self):
        if self.ser:
            self.ser.close()
