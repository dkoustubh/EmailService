import pyttsx3
import threading
from loguru import logger

class AudioAlerter:
    def __init__(self, rate=150):
        self.rate = rate
        # Initialize engine only when needed effectively, or keep one instance.
        # pyttsx3 is not always thread safe, so we run alerts in a dedicated short-lived thread or careful lock.
        # For simplicity in this loop, we will init inside the play method or use a lock.
        pass

    def play_alert(self, message):
        """
        Plays the text message as audio. Non-blocking (runs in thread).
        """
        thread = threading.Thread(target=self._speak, args=(message,))
        thread.start()

    def _speak(self, message):
        try:
            # Re-initializing engine per thread is safer for some OSes to avoid event loop conflicts
            engine = pyttsx3.init()
            engine.setProperty('rate', self.rate)
            engine.say(message)
            engine.runAndWait()
            logger.success("Audio alert played.")
        except Exception as e:
            logger.error(f"Audio alert failed: {e}")
