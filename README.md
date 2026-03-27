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
   git clone https://gitlab.mcsteam.net/mmathy/orca.git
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

---
© 2026 Marcus Mathy
