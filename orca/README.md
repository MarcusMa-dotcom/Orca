# Raspberry Pi Orca GPIO Controller

Ein Python-basiertes Web-Interface zur Steuerung und Überwachung von GPIO-Pins auf einem Raspberry Pi. Das Projekt bietet eine JSON-API und ein modernes Web-Frontend im "Orca"-Design.

## Funktionen

- **Web-Interface**: Dashboard zur Anzeige von Inputs und Steuerung von Outputs.
- **REST API**: JSON-Schnittstelle zum Lesen und Schreiben von GPIO-Status.
- **Mock-Modus**: Entwickeln und Testen auch ohne Raspberry Pi (auf Mac/PC).
- **Orca-Design**: Modernes Dark-Mode Interface.

## Hardware-Konfiguration

Das Programm ist für **12 Inputs** und **12 Outputs** konfiguriert.
Es wird das **BCM**-Nummerierungsschema intern verwendet, aber im Frontend werden auch die physischen Pin-Nummern ("Pin X") angezeigt.

### Pin-Belegung (Raspberry Pi 40-Pin Header)

| BCM (Intern) | Physischer Pin | Funktion | Standard-Richtung |
|--------------|----------------|----------|-------------------|
| 4            | 7              | GPI      | Input             |
| 17           | 11             | GPI      | Input             |
| 27           | 13             | GPI      | Input             |
| 22           | 15             | GPI      | Input             |
| 10           | 19             | GPI      | Input             |
| 9            | 21             | GPI      | Input             |
| 11           | 23             | GPI      | Input             |
| 5            | 29             | GPI      | Input             |
| 6            | 31             | GPI      | Input             |
| 13           | 33             | GPI      | Input             |
| 19           | 35             | GPI      | Input             |
| 26           | 37             | GPI      | Input             |
| **14**       | **8**          | **GPO**  | **Output**        |
| **15**       | **10**         | **GPO**  | **Output**        |
| **18**       | **12**         | **GPO**  | **Output**        |
| **23**       | **16**         | **GPO**  | **Output**        |
| **24**       | **18**         | **GPO**  | **Output**        |
| **25**       | **22**         | **GPO**  | **Output**        |
| **8**        | **24**         | **GPO**  | **Output**        |
| **7**        | **26**         | **GPO**  | **Output**        |
| **12**       | **32**         | **GPO**  | **Output**        |
| **16**       | **36**         | **GPO**  | **Output**        |
| **20**       | **38**         | **GPO**  | **Output**        |
| **21**       | **40**         | **GPO**  | **Output**        |

## Installation

### Voraussetzungen
- Raspberry Pi mit Raspberry Pi OS (oder kompatibel)
- Python 3
- `pip` (Python Package Installer)

### Abhängigkeiten installieren

```bash
pip3 install flask RPi.GPIO
```
*Hinweis: Auf einem Mac/PC wird `RPi.GPIO` simuliert, falls es nicht installiert werden kann.*

## Starten

```bash
python3 app.py
```
Der Server startet standardmäßig auf Port **8080**.
Öffne `http://<IP-des-Pi>:8080` im Browser.

## API Dokumentation

### Status aller Pins abrufen

*   **URL**: `/api/gpio`
*   **Methode**: `GET`
*   **Antwort** (Beispiel):

```json
{
  "gpi": [
    {"pin": 4, "physical": 7, "val": 0},
    ...
  ],
  "gpo": [
    {"pin": 14, "physical": 8, "val": 0},
    ...
  ]
}
```

### Output schalten

*   **URL**: `/api/gpio/<bcm_pin>`
*   **Methode**: `POST`
*   **Header**: `Content-Type: application/json`
*   **Body**: `{"state": 1}` (für AN) oder `{"state": 0}` (für AUS)

**Beispiel (Pin 14 / Physisch 8 einschalten)**:
```bash
curl -X POST -H "Content-Type: application/json" -d '{"state": 1}' http://localhost:8080/api/gpio/14
```
