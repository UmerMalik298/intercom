# Raspberry Pi WebRTC Intercom Endpoint (Patient Side)

This component turns a Raspberry Pi (Pi 3B+, 4B, 5, or Zero 2W) into a dedicated, hardware-triggered, room-isolated patient intercom station for hospital isolation or MRI examination rooms.

---

## 🛠️ Hardware Requirements

1. **Raspberry Pi**: Pi 3B+, 4B, 5, or Zero 2W running Raspberry Pi OS (Bullseye or Bookworm, 64-bit recommended).
2. **Audio Interface**:
   - USB Audio Dongle (e.g. C-Media CM108) or
   - I2S DAC/Amplifier HAT (e.g. HiFiBerry MiniAmp / MAX98357A) or
   - USB Gooseneck / Boundary Microphone with Speaker.
3. **Hardware Push-to-Talk (PTT) Button**:
   - Momentary industrial or medical push button (Normally Open).
   - Connected between **GPIO 17 (Pin 11)** and **GND (Pin 9 or 14)**.
   - Internal pull-up resistor is enabled in software.
4. **Network**: Ethernet (recommended for hospital shielding/MRI rooms) or 5GHz Wi-Fi.

---

## 🔌 Hardware Wiring Diagram

```
+----------------------------------------------------+
| Raspberry Pi GPIO Header                           |
|                                                    |
|  Pin 09 (GND)  -----------------+                  |
|                                 |                  |
|                            [ PTT BUTTON ]          |
|                             (Normally Open)        |
|                                 |                  |
|  Pin 11 (GPIO 17) --------------+                  |
+----------------------------------------------------+
```

*Note: In MRI suites, optical or pneumatic non-ferromagnetic switches can be connected to an opto-isolator module driving GPIO 17 to maintain RF cage integrity.*

---

## 🚀 Quick Installation

Run the automated installer on the Raspberry Pi:

```bash
# Clone the repository
git clone https://github.com/UmerMalik298/WebRTC-InterCom.git
cd WebRTC-InterCom/raspberry_pi

# Make setup script executable
chmod +x setup.sh

# Run setup: setup.sh <ROOM_NUMBER> <BACKEND_URL>
./setup.sh 1 http://192.168.1.100:8000
```

This will:
1. Install system audio and GPIO development libraries.
2. Create an isolated Python virtual environment.
3. Install required packages (`livekit`, `sounddevice`, `gpiozero`).
4. Register and start an autonomous `systemd` daemon (`intercom-room1.service`).

---

## 💻 Manual / Desktop Testing Mode

You can test the patient endpoint on any PC/Mac without physical GPIO hardware:

```bash
pip install -r requirements.txt
python patient_endpoint.py --room room-1 --backend http://localhost:8000 --mock-gpio
```

- When the technician talks, audio streams to your speaker.
- Simulated triggers allow testing PTT without hardware buttons.

---

## 🔒 Security & Performance Features

- **DTLS-SRTP**: WebRTC media frames are encrypted end-to-end between the Pi and the LiveKit SFU.
- **Half-Duplex Duplexing**: Automatically avoids acoustic feedback in small patient rooms by isolating transmit and receive channels.
- **Emergency Priority**: Responds immediately to emergency override signals, muting the microphone and ensuring high-priority broadcast audio cuts through.
