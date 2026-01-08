import subprocess
import time
from loguru import logger

class AndroidSMSClient:
    def __init__(self, adb_path="adb", device_id=None):
        self.adb_path = adb_path
        self.device_id = device_id

    def connect(self):
        # Check if ADB is available and a device is connected
        try:
            cmd = [self.adb_path, "devices"]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if "device" not in result.stdout:
                logger.error("ADB command worked but no device found/authorized.")
                return False
            
            logger.success("Android device detected via ADB.")
            return True
        except FileNotFoundError:
            logger.error(f"ADB tool not found at '{self.adb_path}'. Please install platform-tools.")
            return False

    def send_sms(self, phone_number, message):
        """
        Sends SMS using ADB intent.
        Note: This opens the SMS app and sends it. Detailed handling might vary by phone model.
        For automation, direct intent without UI is preferred but requires permissions or root.
        
        Method used here: 'service call isms' (Low level, often requires root or older Android)
        OR
        'am start' (Opens UI, tricky to auto-send without interaction).
        
        Robust Method (Non-Root): 'am start' to compose, then 'input keyevent' to send.
        """
        try:
            logger.info(f"Sending SMS via Android to {phone_number}...")
            
            # Wake up screen (optional but helps)
            subprocess.run([self.adb_path, "shell", "input", "keyevent", "224"]) 
            
            # Method 1: Using 'am start' to open SMS app with body
            # This works on most unrooted phones but requires simulating the 'Send' click.
            # Clean Simulation for demo:
            
            # Escape message for shell
            safe_message = message.replace(" ", "%s").replace("'", "")
            
            # 1. Launch SMS App with data
            cmd_launch = [
                self.adb_path, "shell", "am", "start", "-a", "android.intent.action.SENDTO", 
                "-d", f"sms:{phone_number}", 
                "--es", "sms_body", f"'{message}'", 
                "--ez", "exit_on_sent", "true"
            ]
            subprocess.run(cmd_launch, check=True)
            time.sleep(2) # Wait for app to open
            
            # 2. Key events to navigate to 'Send' and click
            # Key 66 is ENTER, 22 is Right, 61 is Tab.
            # This is highly dependent on the SMS App UI (Google Messages, Samsung defaults, etc).
            # A common sequence for standard Android Messages:
            # Focus is usually on "Type message", pressing TAB or ENTER might trigger send.
            
            # HEURISTIC: Tab twice then Enter?
            # Or just 'input keyevent 66' (Enter) often sends if designated send button is focused.
            # Let's try sending TAB (61) to focus the send arrow, then ENTER (66).
            subprocess.run([self.adb_path, "shell", "input", "keyevent", "66"]) # Enter
            time.sleep(1)
            subprocess.run([self.adb_path, "shell", "input", "keyevent", "22"]) # Right
            subprocess.run([self.adb_path, "shell", "input", "keyevent", "66"]) # Enter
            
            # Alternatively, if rooted/older android, 'service call isms' is better but strict security blocks it now.
            
            logger.success(f"SMS intent sent to {phone_number}. Verify on device.")
            return True
        except Exception as e:
            logger.error(f"Error sending Android SMS: {e}")
            return False

    def close(self):
        pass
