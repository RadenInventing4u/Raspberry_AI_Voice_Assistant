[English](README.md) | [Bahasa Indonesia](README.id.md)

# JARVIS - Asisten Suara AI Mandiri Berbasis Raspberry Pi

Asisten suara berbasis kecerdasan buatan yang berjalan mandiri di Raspberry Pi menggunakan Groq API, pengenalan suara (*Speech-to-Text*), sintesis suara (*Text-to-Speech*), serta integrasi *Function Calling* untuk aktivitas harian dan kalkulasi Teknik Elektro.

## Persiapan Awal & Spesifikasi Laptop

### 1. Spesifikasi Laptop / PC Pengendali
Karena seluruh program Python berjalan langsung di dalam Raspberry Pi dan pemrosesan AI ditangani oleh server Groq, laptop hanya berfungsi sebagai terminal remote SSH dan editor kode:
- **Sistem Operasi:** Windows 10/11, macOS, atau Linux.
- **Prosesor & RAM:** Prosesor dual-core standar dengan minimal **RAM 4 GB** (disarankan 8 GB agar VS Code Remote-SSH berjalan lancar).
- **Jaringan & Perangkat:** Koneksi Wi-Fi/LAN dalam satu jaringan dengan Raspberry Pi, serta pembaca kartu (*card reader*) microSD.

### 2. Perangkat Lunak Wajib (Sebelum Membuka VS Code)
1. **[Raspberry Pi Imager](https://www.raspberrypi.com/software/):** Unduh dan instal di laptop untuk memasang (*flashing*) sistem operasi **Raspberry Pi OS Lite (64-bit)** (disarankan untuk performa mode *headless* tanpa layar) ke kartu microSD minimal 16 GB Class 10.
   - *Penting:* Sebelum menekan tombol tulis (*Write*), buka menu **Edit Settings (OS Customisation)** di Raspberry Pi Imager untuk mengatur **Hostname**, **Username & Password**, **Nama & Sandi Wi-Fi**, serta mencentang **Enable SSH (Password Authentication)**.
2. **[Visual Studio Code](https://code.visualstudio.com/):** Instal di laptop, lalu pasang ekstensi **Remote - SSH** (`ms-vscode-remote.remote-ssh`) agar kamu bisa mengedit kode langsung di dalam Raspberry Pi secara nirkabel (`ssh <username>@<hostname>.local`).
3. **[Python 3](https://www.python.org/downloads/):** Sudah terpasang bawaan di Raspberry Pi OS (instal di laptop hanya jika ingin mengecek sintaks secara lokal).

## Kebutuhan Perangkat Keras
- **Board:** Raspberry Pi 3 / 4 / 5 (diuji pada mode *headless* tanpa layar).
- **Input Audio (Wajib):** **Mikrofon USB**, **Headset berkepala USB**, atau **Converter USB Sound Card** jika memakai headset jack 3,5 mm. *(Catatan: Port jack 3,5 mm bawaan Raspberry Pi hanya mendukung output suara TRS dan tidak memiliki jalur mikrofon).*
- **Output Audio (Bebas Pilih):**
  - **Speaker Bluetooth:** Terhubung otomatis saat Raspberry Pi menyala menggunakan alamat `BT_MAC` di file `.env`.
  - **Headset / Speaker Kabel USB:** Langsung aktif tanpa konfigurasi tambahan cukup dengan mengosongkan `BT_MAC=""` di file `.env`.

## 📁 Struktur Proyek

```text
Raspberry_AI_Voice_Assistant/
├── piper_tts/                  # Biner & model suara Piper TTS lokal (tidak di git)
├── venv/                       # Virtual environment Python (tidak di git)
├── .env                        # Kredensial API key & MAC Bluetooth pribadi (tidak di git)
├── .env.example                # Template konfigurasi variabel lingkungan
├── .gitignore                  # Daftar file dan folder yang dikecualikan dari Git
├── README.md                   # Dokumentasi utama proyek (Bahasa Inggris)
├── README.id.md                # Dokumentasi lengkap proyek (Bahasa Indonesia)
├── requirements.txt            # Daftar pustaka Python yang dibutuhkan
├── jarvis_groq_full.py         # Skrip utama produksi (Groq LLM, STT/TTS, tools, mode siaga)
├── jarvis_voice_full.py        # Varian alur asisten suara lengkap (eksperimen)
├── jarvis_agent.py             # Prototipe dasar agen AI & function calling
├── jarvis_agent_web.py         # Varian agen AI dengan fokus pencarian web
├── jarvis_local_piper.py       # Varian TTS offline menggunakan Piper TTS
├── jarvis_local_gtts.py        # Varian TTS menggunakan Google TTS (gTTS)
├── test_tts.py                 # Skrip pengujian output audio & TTS
└── jarvis.log                  # Log aktivitas layanan latar belakang (tidak di git)
```

## Instalasi & Konfigurasi (Di Dalam VS Code Remote-SSH)

### 1. Konfigurasi Wi-Fi Raspberry Pi (Opsional)
Jika suatu saat perlu menyambungkan Raspberry Pi ke jaringan Wi-Fi baru melalui terminal, ganti *placeholder* di bawah ini dengan nama dan sandi Wi-Fi milikmu:
```bash
sudo nmcli dev wifi connect "ISI_NAMA_WIFI_KAMU" password "ISI_PASSWORD_WIFI_ANDA"
```

### 2. Unduh Repositori & Instal Pustaka
```bash
git clone [https://github.com/RadenInventing4u/Raspberry_AI_Voice_Assistant.git](https://github.com/RadenInventing4u/Raspberry_AI_Voice_Assistant.git)
cd Raspberry_AI_Voice_Assistant
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Pairing Speaker Bluetooth (Opsional — Lewati Jika Memakai Headset USB)
Setiap speaker Bluetooth memiliki alamat MAC fisik yang berbeda. Lakukan pemindaian mandiri satu kali melalui terminal:
```bash
bluetoothctl
scan on
# Nyalakan speaker Bluetooth, tunggu kode XX:XX:XX:XX:XX:XX muncul, lalu ketik:
pair XX:XX:XX:XX:XX:XX
trust XX:XX:XX:XX:XX:XX
connect XX:XX:XX:XX:XX:XX
exit
```

### 4. Pengaturan File `.env`
Salin template `.env.example` menjadi `.env`, lalu masukkan API key dan alamat MAC perangkatmu:
```bash
cp .env.example .env
nano .env
```
Contoh isi `.env`:
```env
GROQ_API_KEY="ISI_API_KEY_GROQ_KAMU_DI_SINI"
BT_MAC="XX:XX:XX:XX:XX:XX"
```
*(Biarkan `BT_MAC=""` kosong jika menggunakan headset atau speaker kabel USB).*

## Panduan Penggunaan
- **Menjalankan Manual (Pengujian):**
  ```bash
  source venv/bin/activate
  python jarvis_groq_full.py
  ```
- **Mode Mandiri (Tanpa Laptop):** Pasang mikrofon/headset USB, nyalakan speaker Bluetooth (jika memakai Bluetooth), lalu hubungkan daya Raspberry Pi. Tunggu sekitar 30–40 detik hingga suara indikator aktif terdengar.
- **Memantau Log via SSH / VS Code:** `tail -f jarvis.log`
- **Memuat Ulang Layanan Latar Belakang:** `systemctl --user restart jarvis.service`

## Daftar Perintah Suara Utama
- **"Matikan sistem" / "Diam dulu"** — Masuk ke mode siaga senyap.
- **"Nyalakan sistem" / "Halo Jarvis"** — Mengaktifkan kembali sistem dari mode siaga.
- **"Hapus ingatan" / "Reset obrolan"** — Membersihkan riwayat percakapan terakhir.
- **"Matikan raspberry"** — Melakukan *safe shutdown* sebelum mencabut kabel daya.