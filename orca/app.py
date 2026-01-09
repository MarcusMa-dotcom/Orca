import os
import json
import time
from flask import Flask, render_template, request, jsonify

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
# 12 Inputs, 12 Outputs
# Mapping BCM to Physical Pins (approximate for 40-pin header)
PIN_MAPPING = {
    # GPI (Inputs)
    4: 7, 17: 11, 27: 13, 22: 15, 10: 19, 9: 21, 
    11: 23, 5: 29, 6: 31, 13: 33, 19: 35, 26: 37,
    # GPO (Outputs)
    14: 8, 15: 10, 18: 12, 23: 16, 24: 18, 25: 22, 
    8: 24, 7: 26, 12: 32, 16: 36, 20: 38, 21: 40
}

GPI_PINS = [4, 17, 27, 22, 10, 9, 11, 5, 6, 13, 19, 26] # Inputs
GPO_PINS = [14, 15, 18, 23, 24, 25, 8, 7, 12, 16, 20, 21] # Outputs

# Initialize GPIO
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

for pin in GPI_PINS:
    GPIO.setup(pin, GPIO.IN)

for pin in GPO_PINS:
    GPIO.setup(pin, GPIO.OUT)
    GPIO.output(pin, GPIO.LOW) # Initialize outputs to LOW

# --- Routes ---

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/gpio', methods=['GET'])
def get_gpio():
    """Returns the status of all configured GPIO pins."""
    data = {
        "gpi": [],
        "gpo": []
    }
    
    for pin in GPI_PINS:
        data["gpi"].append({
            "pin": pin,
            "physical": PIN_MAPPING.get(pin, "?"),
            "val": GPIO.input(pin)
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
    """Sets the state of a GPO pin."""
    if pin not in GPO_PINS:
        return jsonify({"error": "Invalid pin or not an output pin"}), 400
    
    content = request.json
    state = content.get('state')
    
    if state not in [0, 1]:
         return jsonify({"error": "Invalid state. Use 0 or 1"}), 400
         
    GPIO.output(pin, state)
    return jsonify({"success": True, "pin": pin, "new_state": state})

if __name__ == '__main__':
    try:
        # Host 0.0.0.0 to be accessible externally
        app.run(host='0.0.0.0', port=8080, debug=True)
    finally:
        GPIO.cleanup()
