# Orca GPIO Controller

Ein modernes, webbasiertes Dashboard zur Steuerung und Überwachung der GPIO-Pins eines Raspberry Pi.

![Dashboard Overview](img/dashboard.png)

## Features

- **12x12 GPIO Matrix**: 12 konfigurierte Eingänge (GPI) und 12 Ausgänge (GPO).
- **Echtzeit-Überwachung**: Die Status der Eingänge werden sekündlich aktualisiert.
- **Interaktive Steuerung**: Ausgänge können per Web-Switch geschaltet werden.
- **Sensor-Support**: Integrierte Visualisierung für den **GY-521** (MPU-6050) Beschleunigungssensor (über I2C).
- **Netzwerk-Konfiguration**: Wechsel zwischen DHCP und statischer IP direkt über die Weboberfläche (schreibt in `/etc/dhcpcd.conf`).
- **System-Power**: Reboot-Funktion für den Raspberry Pi.
- **Developer Mode**: Simulation von Eingängen für Testzwecke ohne Hardware.

## Walkthrough

### 1. Dashboard
Das Haupt-Dashboard zeigt alle 24 konfigurierten Pins übersichtlich an. Die Eingänge sind schreibgeschützt (außer im Developer Mode), während die Ausgänge direkt geschaltet werden können.

### 2. Gyroskop
Hier werden die Daten des GY-521 Sensors (Rotation und Beschleunigung) in Echtzeit visualisiert.

![Gyroscope Tab](img/gyroscope.png)

### 3. Einstellungen
In den Einstellungen kann die Netzwerkverbindung konfiguriert werden. Die Änderungen werden direkt auf dem Raspberry Pi OS angewendet.

![Settings Tab](img/settings.png)

## Installation

### Voraussetzungen
- Raspberry Pi (mit Raspberry Pi OS)
- Python 3.7+
- I2C aktiviert (für den GY-521)

### Schritte
1. Repository klonen:
   ```bash
   git clone https://github.com/MarcusMa-dotcom/Orca.git
   cd orca
   ```

2. Abhängigkeiten installieren:
   ```bash
   pip3 install flask
   ```
   *(Hinweis: Auf dem Pi sollte `RPi.GPIO` bereits vorinstalliert sein. Falls nicht: `pip3 install RPi.GPIO`)*

3. App starten:
   ```bash
   python3 app.py
   ```
   Die App ist nun unter `http://<raspberry-pi-ip>:8080` erreichbar.

## Hardware-Anschluss (GY-521)
| GY-521 Pin | Raspberry Pi |
| :--- | :--- |
| VCC | Pin 1 (3.3V) |
| GND | Pin 6 (GND) |
| SDA | Pin 3 (GPIO 2) |
| SCL | Pin 5 (GPIO 3) |

## REST-API Schnittstelle

Die Applikation stellt eine JSON-basierte API zur Verfügung, die für Integrationen genutzt werden kann.

### GPIO Status abfragen
**`GET /api/gpio`**
Gibt den aktuellen Status aller konfigurierten Pins zurück.
- **Response:**
  ```json
  {
    "demo_mode": false,
    "gpi": [{"pin": 21, "physical": 40, "val": 0}, ...],
    "gpo": [{"pin": 10, "physical": 19, "val": 1}, ...]
  }
  ```

### Pin schalten
**`POST /api/gpio/<bcm_pin>`**
Schaltet einen GPO-Pin (oder simuliert einen GPI-Pin im Developer Mode).
- **Payload:** `{"state": 0|1}`
- **Response:** `{"success": true, "pin": 10, "new_state": 1}`

### Gyroskop-Daten
**`GET /api/gyro`**
Gibt die aktuellen Werte (Rotation und Beschleunigung) zurück.
- **Response:**
  ```json
  {
    "acceleration": {"x": 0.1, "y": -0.2, "z": 1.0},
    "rotation": {"x": 1.5, "y": 0.0, "z": -0.5}
  }
  ```

### Netzwerk-Einstellungen
**`GET /api/system/network`**
Gibt die aktuelle Konfiguration zurück.

**`POST /api/system/network`**
Setzt neue Netzwerk-Einstellungen und wendet diese an.
- **Payload:**
  ```json
  {
    "mode": "static",
    "ip": "192.168.1.50",
    "mask": "255.255.255.0",
    "gateway": "192.168.1.1"
  }
  ```

### System Reboot
**`POST /api/system/reboot`**
Triggert einen sofortigen Neustart des Raspberry Pi (`sudo reboot`).

---
© 2026 Marcus Mathy
