[English](README.md) | [Bahasa Indonesia](README.id.md)

# JARVIS - Autonomous Raspberry Pi AI Voice Assistant

An autonomous voice assistant built for Raspberry Pi using the Groq API, Speech-to-Text, Text-to-Speech, and integrated Function Calling tools for daily tasks and Electrical Engineering calculations.

## Prerequisites & Host Laptop Specifications

### 1. Host Laptop / PC Requirements
Because all Python services run directly on the Raspberry Pi and AI inference is handled by Groq Cloud, your laptop only acts as an SSH remote terminal and code editor:
- **OS:** Windows 10/11, macOS, or Linux.
- **CPU & RAM:** Any dual-core processor with at least **4 GB RAM** (8 GB recommended for smooth VS Code Remote-SSH usage).
- **Network & Storage:** Wi-Fi/LAN on the same local network as the Raspberry Pi, plus a microSD card reader.

### 2. Required Software (Before Opening VS Code)
1. **[Raspberry Pi Imager](https://www.raspberrypi.com/software/):** Download and install on your laptop to flash **Raspberry Pi OS Lite (64-bit)** (recommended for headless performance) onto a microSD card (minimum 16 GB, Class 10).
   - *Important:* Before writing the OS, click **Edit Settings (OS Customisation)** in Raspberry Pi Imager to pre-configure your **Hostname**, **Username/Password**, **Wi-Fi SSID & Password**, and enable **SSH (Password Authentication)**.
2. **[Visual Studio Code](https://code.visualstudio.com/):** Install on your host laptop, then install the **Remote - SSH** extension (`ms-vscode-remote.remote-ssh`) to connect wirelessly to your Raspberry Pi (`ssh <username>@<hostname>.local`).
3. **[Python 3](https://www.python.org/downloads/):** Pre-installed on Raspberry Pi OS (install on your host laptop only if you want local syntax checking).

## Hardware Requirements
- **Board:** Raspberry Pi 3 / 4 / 5 (tested in headless mode).
- **Audio Input (Required):** **USB Microphone**, **USB Headset**, or a **3.5mm TRRS-to-USB Sound Card Converter**. *(Note: The Raspberry Pi's built-in 3.5mm audio jack is TRS output-only and does not support microphone input).*
- **Audio Output (Flexible):**
  - **Bluetooth Speaker:** Supported via automatic connection on startup using `BT_MAC` in `.env`.
  - **Wired USB Headset / Speaker:** Supported out-of-the-box by leaving `BT_MAC=""` empty in `.env`.

## 📁 Project Structure

```text
Raspberry_AI_Voice_Assistant/
├── piper_tts/                  # Local Piper TTS binary & voice models (not in git)
├── venv/                       # Python virtual environment (not in git)
├── .env                        # Private API keys & Bluetooth MAC address (not in git)
├── .env.example                # Environment variables configuration template
├── .gitignore                  # Files and folders excluded from Git tracking
├── README.md                   # Main project documentation (English)
├── README.id.md                # Full project documentation (Indonesian)
├── requirements.txt            # Required Python dependencies list
├── jarvis_groq_full.py         # Main production script (Groq LLM, STT/TTS, tools, standby)
├── jarvis_voice_full.py        # Full voice pipeline variant (experimental)
├── jarvis_agent.py             # Core AI agent & function calling prototype
├── jarvis_agent_web.py         # AI agent variant focused on web search tools
├── jarvis_local_piper.py       # Offline TTS variant using Piper TTS
├── jarvis_local_gtts.py        # Online TTS variant using Google TTS (gTTS)
├── test_tts.py                 # Audio output & TTS diagnostic test script
└── jarvis.log                  # Background systemd service runtime log (not in git)
```

## Setup & Installation (Inside VS Code Remote-SSH)

### 1. Headless Wi-Fi Configuration (Optional)
If you need to connect your Raspberry Pi to a different Wi-Fi network later via terminal, replace the placeholders below:
```bash
sudo nmcli dev wifi connect "YOUR_WIFI_NAME" password "YOUR_WIFI_PASSWORD"
```

### 2. Clone & Install Dependencies
```bash
git clone [https://github.com/RadenInventing4u/Raspberry_AI_Voice_Assistant.git](https://github.com/RadenInventing4u/Raspberry_AI_Voice_Assistant.git)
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
- **Manual Run (Testing):**
  ```bash
  source venv/bin/activate
  python jarvis_groq_full.py
  ```
- **Standalone Mode:** Connect your USB microphone/headset, turn on your Bluetooth speaker (if used), and power on the Raspberry Pi. Wait ~30–40 seconds until the startup voice prompt plays.
- **Monitor Logs via SSH:** `tail -f jarvis.log`
- **Restart Background Service:** `systemctl --user restart jarvis.service`