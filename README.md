[English](README.md) | [Bahasa Indonesia](README.id.md)

# JARVIS - Autonomous Raspberry Pi AI Voice Assistant

An autonomous voice assistant built for Raspberry Pi using the Groq API, Speech-to-Text, Text-to-Speech, and integrated Function Calling tools for daily tasks and Electrical Engineering calculations.

## Hardware Requirements
- **Board:** Raspberry Pi 3 / 4 / 5 (tested in headless mode).
- **Audio Input (Required):** **USB Microphone**, **USB Headset**, or a **3.5mm TRRS-to-USB Sound Card Converter**. *(Note: The Raspberry Pi's built-in 3.5mm audio jack is TRS output-only and does not support microphone input).*
- **Audio Output (Flexible):**
  - **Bluetooth Speaker:** Supported via automatic connection on startup using `BT_MAC` in `.env`.
  - **Wired USB Headset / Speaker:** Supported out-of-the-box by leaving `BT_MAC=""` empty in `.env`.

## Setup & Installation

### 1. Headless Wi-Fi Configuration
If connecting your Raspberry Pi to a new Wi-Fi network via terminal, replace the placeholders below with your actual network credentials:
```bash
sudo nmcli dev wifi connect "YOUR_WIFI_NAME" password "YOUR_WIFI_PASSWORD"
```

### 2. Clone & Install Dependencies
```bash
git clone https://github.com/RadenInventing4u/Raspberry_AI_Voice_Assistant.git
cd Raspberry_AI_Voice_Assistant
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Bluetooth Speaker Pairing (Optional — Skip if Using USB Audio)
Each Bluetooth speaker has a unique hardware MAC address. Scan and trust your device once:
```bash
bluetoothctl
scan on
# Turn on your Bluetooth speaker, wait until XX:XX:XX:XX:XX:XX appears, then run:
pair XX:XX:XX:XX:XX:XX
trust XX:XX:XX:XX:XX:XX
connect XX:XX:XX:XX:XX:XX
exit
```

### 4. Configure Environment Variables
Copy `.env.example` to `.env` and fill in your credentials:
```bash
cp .env.example .env
nano .env
```
Example `.env` configuration:
```env
GROQ_API_KEY="YOUR_GROQ_API_KEY"
BT_MAC="XX:XX:XX:XX:XX:XX"
```
*(Leave `BT_MAC=""` empty if using a wired USB headset or speaker).*

## Usage
- **Standalone Mode:** Connect your USB microphone/headset, turn on your Bluetooth speaker (if used), and power on the Raspberry Pi. Wait ~30–40 seconds until the startup voice prompt plays.
- **Monitor Logs via SSH:** `tail -f jarvis.log`
- **Restart Background Service:** `systemctl --user restart jarvis.service`