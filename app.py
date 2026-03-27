import os
import json
import time
import subprocess
import random
from flask import Flask, render_template, request, jsonify

CONFIG_FILE = "network_config.json"

def load_network_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                return json.load(f)
        except:
            pass
    # Default config
    return {
        "mode": "dhcp", # or 'static'
        "ip": "",
        "mask": "255.255.255.0",
        "gateway": "",
        "demo_mode": False
    }

def save_network_config(config):
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=4)

app = Flask(__name__)

# --- GPIO Setup ---
# Try to import RPi.GPIO, fall back to Mock if not available (e.g. on Mac)
try:
    import RPi.GPIO as GPIO
    GPIO_AVAILABLE = True
except ImportError:
    GPIO_AVAILABLE = False
    print("RPi.GPIO not found. Using MockGPIO.")

class MockGPIO:
    BCM = "BCM"
    OUT = "OUT"
    IN = "IN"
    HIGH = 1
    LOW = 0
    _pins = {}

    @classmethod
    def setmode(cls, mode):
        print(f"MockGPIO: Set mode to {mode}")

    @classmethod
    def setup(cls, pin, mode):
        cls._pins[pin] = {"mode": mode, "state": 0}
        # In a real scenario inputs might float, but we'll init to 0
        print(f"MockGPIO: Setup pin {pin} as {mode}")

    @classmethod
    def output(cls, pin, state):
        if pin in cls._pins:
            cls._pins[pin]["state"] = state
            print(f"MockGPIO: Set pin {pin} to {state}")

    @classmethod
    def input(cls, pin):
        # Simulate some changing values for inputs if needed, or just return stored mock state
        # For demo, let's just return 0 or random? Let's return the stored state which defaults to 0.
        # Ideally inputs are driven by external hardware.
        return cls._pins.get(pin, {}).get("state", 0)
    
    @classmethod
    def cleanup(cls):
        cls._pins = {}
        print("MockGPIO: Cleanup")

    @classmethod
    def setwarnings(cls, flag):
        pass

if not GPIO_AVAILABLE:
    GPIO = MockGPIO

# --- Pin Configuration ---
# 12 Inputs, 12 Outputs (Requested: Pin 7-18 IN, 19-30 OUT)
# Mapping BCM to Physical Pins
PIN_MAPPING = {
    # GPI (Inputs 1-12) - Moved 2/3 to 21/26 for I2C
    21: 40, 26: 37, 4: 7, 14: 8, 15: 10, 17: 11, 18: 12, 27: 13, 22: 15, 23: 16, 24: 18, 6: 31,
    # GPO (Outputs 1-12)
    10: 19, 9: 21, 25: 22, 11: 23, 8: 24, 7: 26, 5: 29, 
    12: 32, 13: 33, 19: 35, 16: 36, 20: 38
}

# Sorted by Physical Pin Number (Approx)
GPI_PINS = [4, 14, 15, 17, 18, 27, 22, 23, 24, 6, 26, 21] 
GPO_PINS = [10, 9, 25, 11, 8, 7, 5, 12, 13, 19, 16, 20]

# Initialize GPIO
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

for pin in GPI_PINS:
    GPIO.setup(pin, GPIO.IN)

for pin in GPO_PINS:
    GPIO.setup(pin, GPIO.OUT)
    GPIO.output(pin, GPIO.LOW) # Initialize outputs to LOW

# --- Routes ---

# Demo State Storage
gpi_demo_states = {pin: 0 for pin in GPI_PINS}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/gpio', methods=['GET'])
def get_gpio():
    """Returns the status of all configured GPIO pins."""
    config = load_network_config()
    demo_mode = config.get("demo_mode", False)
    
    data = {
        "gpi": [],
        "gpo": [],
        "demo_mode": demo_mode
    }
    
    for pin in GPI_PINS:
        # In Demo Mode, return the simulated state. Otherwise read hardware.
        val = gpi_demo_states.get(pin, 0) if demo_mode else GPIO.input(pin)
        data["gpi"].append({
            "pin": pin,
            "physical": PIN_MAPPING.get(pin, "?"),
            "val": val
        })
        
    for pin in GPO_PINS:
        # For outputs, we can read back the state we set (or current state)
        # In RPi.GPIO, checking input() on an output pin reads the actual status
        data["gpo"].append({
            "pin": pin,
            "physical": PIN_MAPPING.get(pin, "?"),
            "val": GPIO.input(pin) # Read current state
        })
        
    return jsonify(data)

@app.route('/api/gpio/<int:pin>', methods=['POST'])
def set_gpio(pin):
    """Sets the state of a pin (GPO usually, or GPI if Demo Mode is on)."""
    config = load_network_config()
    demo_mode = config.get("demo_mode", False)
    
    # Check if pin is GPO or (GPI and Demo Mode)
    is_gpo = pin in GPO_PINS
    is_gpi = pin in GPI_PINS
    
    if not is_gpo and not (is_gpi and demo_mode):
        return jsonify({"error": "Pin not writeable (Is it an Input? Enable Demo Mode to simulate inputs)"}), 400
    
    content = request.json
    state = content.get('state')
    
    if state not in [0, 1]:
         return jsonify({"error": "Invalid state. Use 0 or 1"}), 400
         
    if is_gpo:
        GPIO.output(pin, state)
    elif is_gpi and demo_mode:
        gpi_demo_states[pin] = state
        
    return jsonify({"success": True, "pin": pin, "new_state": state})

# --- Helper Functions ---
def calculate_cidr(mask):
    """Converts a subnet mask (e.g. 255.255.255.0) to CIDR suffix (e.g. 24)."""
    try:
        return sum([bin(int(x)).count('1') for x in mask.split('.')])
    except:
        return 24 # Default

def apply_network_config(config):
    """Applies network configuration to /etc/dhcpcd.conf on Raspberry Pi."""
    DHCPCD_FILE = "/etc/dhcpcd.conf"
    
    # Check if we can/should write to the file
    if not os.path.exists(DHCPCD_FILE):
        print(f"WARNING: {DHCPCD_FILE} not found. Running in simulation mode (not on a Pi?)")
        # In simulation ID, we might write to a local dummy file for verification
        DHCPCD_FILE = "dhcpcd.conf.mock"
    
    try:
        # Read existing content
        if os.path.exists(DHCPCD_FILE):
            with open(DHCPCD_FILE, 'r') as f:
                lines = f.readlines()
        else:
            lines = []

        # Filter out existing blocks for eth0 to ensure clean state
        # A block starts with 'interface eth0' and generally ends at next interface or EOF.
        # Simple parser: Remove all lines starting with 'interface eth0' and following 2-3 lines relating to it.
        # Better safety: Read all, keep everything NOT related to eth0
        
        new_lines = []
        skip_block = False
        for line in lines:
            if line.strip().startswith("interface eth0"):
                skip_block = True
            elif skip_block and (line.strip().startswith("interface") or line.strip() == ""):
                 # End of block if new interface or empty line (simple heuristic)
                 # Actually dhcpcd.conf syntax is loose.
                 # Safest approach for this agent task: remove specific static config lines if they follow interface eth0
                 if line.strip().startswith("interface"):
                     skip_block = False
                     new_lines.append(line)
                 continue # Skip lines while in eth0 block
            elif skip_block:
                continue
            else:
                new_lines.append(line)
        
        # Add new configuration
        mode = config.get('mode', 'dhcp')
        
        # If DHCP, we don't need to add anything for eth0 (default behavior)
        # unless fallback is needed, but user wants simple switch.
        
        if mode == 'static':
            ip = config.get('ip')
            mask = config.get('mask')
            gateway = config.get('gateway')
            
            if ip and mask and gateway:
                cidr = calculate_cidr(mask)
                new_lines.append(f"\ninterface eth0\n")
                new_lines.append(f"static ip_address={ip}/{cidr}\n")
                new_lines.append(f"static routers={gateway}\n")
                new_lines.append(f"static domain_name_servers=8.8.8.8 8.8.4.4\n")
        
        # Write back
        with open(DHCPCD_FILE, 'w') as f:
            f.writelines(new_lines)
            
        print(f"Updated {DHCPCD_FILE} successfully.")
        
        # Restart networking (Real Pi command)
        # subprocess.run(["sudo", "systemctl", "restart", "dhcpcd"])
        print("SIMULATION: sudo systemctl restart dhcpcd executed.")
        return True
        
    except Exception as e:
        print(f"Error applying network config: {e}")
        return False

@app.route('/api/system/reboot', methods=['POST'])
def reboot_system():
    """Reboots the system (simulated on non-Pi)."""
    # In real scenario: subprocess.run(["sudo", "reboot"])
    if not GPIO_AVAILABLE:
        print("MOCK: System Reboot Requested")
        return jsonify({"success": True, "message": "System rebooting (Mock)"})
    else:
        # Dangerous to actually reboot user's machine if they run this locally on linux
        # So we'll check if we are reasonably sure we are on a Pi or just warn.
        try:
             # Execute actual reboot for Pi
             subprocess.run(["sudo", "reboot"]) 
             return jsonify({"success": True, "message": "System reboot initiated"})
        except Exception as e:
             return jsonify({"error": str(e)}), 500

@app.route('/api/system/network', methods=['GET', 'POST'])
def network_settings():
    """Get or Set network configuration."""
    if request.method == 'GET':
        return jsonify(load_network_config())
    
    # POST
    new_config = request.json
    # Validate basics
    mode = new_config.get('mode')
    if mode not in ['dhcp', 'static']:
        return jsonify({"error": "Invalid mode"}), 400
        
    # Save config
    save_network_config(new_config)
    
    # Apply Config
    success = apply_network_config(new_config)
    
    return jsonify({"success": success, "config": new_config})

@app.route('/api/gyro', methods=['GET'])
def get_gyro():
    """Returns simulated Gyroscope (GY-521) data."""
    # Simulate some moving data
    # Rotation (degrees/sec)
    rot_x = round(random.uniform(-10.0, 10.0), 2)
    rot_y = round(random.uniform(-10.0, 10.0), 2)
    rot_z = round(random.uniform(-10.0, 10.0), 2)
    
    # Acceleration (g)
    acc_x = round(random.uniform(-1.5, 1.5), 2)
    acc_y = round(random.uniform(-1.5, 1.5), 2)
    acc_z = round(random.uniform(0.9, 1.1), 2) # Simulate gravity on Z
    
    return jsonify({
        "rotation": {"x": rot_x, "y": rot_y, "z": rot_z},
        "acceleration": {"x": acc_x, "y": acc_y, "z": acc_z}
    })

if __name__ == '__main__':
    try:
        # Host 0.0.0.0 to be accessible externally
        app.run(host='0.0.0.0', port=8080, debug=True)
    finally:
        GPIO.cleanup()
