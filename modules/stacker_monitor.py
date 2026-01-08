from loguru import logger
import random
import time

# Try importing pymodbus, handle failure gracefully for the mockup
try:
    from pymodbus.client import ModbusTcpClient
except ImportError:
    ModbusTcpClient = None

class StackerMonitor:
    def __init__(self, config):
        self.config = config
        self.client = None
        self.last_status = None
        
    def connect(self):
        if self.config.PLC_TYPE == 'MODBUS':
            if not ModbusTcpClient:
                logger.error("pymodbus not installed. Cannot use MODBUS mode.")
                return
            
            logger.info(f"Connecting to PLC at {self.config.PLC_IP}:{self.config.PLC_PORT}...")
            self.client = ModbusTcpClient(self.config.PLC_IP, port=self.config.PLC_PORT)
            connected = self.client.connect()
            if connected:
                logger.success("Connected to PLC.")
            else:
                logger.error("Failed to connect to PLC.")
        elif self.config.PLC_TYPE == 'MOCK':
            logger.info("Using MOCK PLC connection.")
            
    def get_status(self):
        """
        Returns 'AUTO' or 'MANUAL'
        """
        if self.config.PLC_TYPE == 'MOCK':
            # Simulation: Randomly switch to manual every now and then for testing
            # For real usage, you'd delete the random logic.
            # Let's say it's usually AUTO
            return self._mock_status()

        elif self.config.PLC_TYPE == 'MODBUS':
            if not self.client:
                self.connect()
                if not self.client:
                    return 'UNKNOWN'
            
            try:
                # Example: Reading Holding Register. Adjust Modbus function code as needed.
                # Assuming 1 = AUTO, 0 = MANUAL
                result = self.client.read_holding_registers(address=self.config.PLC_MODE_REGISTER, count=1)
                if not result.isError():
                    value = result.registers[0]
                    return 'AUTO' if value == 1 else 'MANUAL'
                else:
                    logger.error("Error reading Modbus register.")
                    return 'UNKNOWN'
            except Exception as e:
                logger.error(f"Modbus Exception: {e}")
                self.client = None # Reset connection
                return 'UNKNOWN'
                
        return 'UNKNOWN'

    def _mock_status(self):
        # SIMULATION LOGIC FOR DEMONSTRATION
        # Create a file called 'mock_status.txt' to control it externally
        try:
            with open("mock_status.txt", "r") as f:
                content = f.read().strip().upper()
                if content in ['AUTO', 'MANUAL']:
                    return content
        except FileNotFoundError:
            pass
            
        return 'AUTO'
