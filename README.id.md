[English](README.md) | [Bahasa Indonesia](README.id.md)

# JARVIS - Asisten Suara AI Mandiri Berbasis Raspberry Pi

Asisten suara berbasis kecerdasan buatan yang berjalan mandiri di Raspberry Pi menggunakan Groq API, pengenalan suara (*Speech-to-Text*), sintesis suara (*Text-to-Speech*), serta integrasi *Function Calling* untuk aktivitas harian dan kalkulasi Teknik Elektro.

## Kebutuhan Perangkat Keras
- **Board:** Raspberry Pi 3 / 4 / 5 (diuji pada mode *headless* tanpa layar).
- **Input Audio (Wajib):** **Mikrofon USB**, **Headset berkepala USB**, atau **Converter USB Sound Card** jika memakai headset jack 3,5 mm. *(Catatan: Port jack 3,5 mm bawaan Raspberry Pi hanya mendukung output suara TRS dan tidak memiliki jalur mikrofon).*
- **Output Audio (Bebas Pilih):**
  - **Speaker Bluetooth:** Terhubung otomatis saat Raspberry Pi menyala menggunakan alamat `BT_MAC` di file `.env`.
  - **Headset / Speaker Kabel USB:** Langsung aktif tanpa konfigurasi tambahan cukup dengan mengosongkan `BT_MAC=""` di file `.env`.

## Persiapan & Instalasi

### 1. Konfigurasi Wi-Fi Raspberry Pi (Mode Headless)
Jika menghubungkan Raspberry Pi ke jaringan Wi-Fi baru melalui terminal, ganti *placeholder* di bawah ini dengan nama dan sandi Wi-Fi milikmu:
```bash
sudo nmcli dev wifi connect "ISI_NAMA_WIFI_KAMU" password "ISI_PASSWORD_WIFI_ANDA"
```

### 2. Unduh Repositori & Instal Pustaka
```bash
git clone https://github.com/RadenInventing4u/Raspberry_AI_Voice_Assistant.git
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
- **Mode Mandiri (Tanpa Laptop):** Pasang mikrofon/headset USB, nyalakan speaker Bluetooth (jika memakai Bluetooth), lalu hubungkan daya Raspberry Pi. Tunggu sekitar 30–40 detik hingga suara indikator aktif terdengar.
- **Memantau Log via SSH / VS Code:** `tail -f jarvis.log`
- **Memuat Ulang Layanan Latar Belakang:** `systemctl --user restart jarvis.service`

## Daftar Perintah Suara Utama
- **"Matikan sistem" / "Diam dulu"** — Masuk ke mode siaga senyap.
- **"Nyalakan sistem" / "Halo Jarvis"** — Mengaktifkan kembali sistem dari mode siaga.
- **"Hapus ingatan" / "Reset obrolan"** — Membersihkan riwayat percakapan terakhir.
- **"Matikan raspberry"** — Melakukan *safe shutdown* sebelum mencabut kabel daya.