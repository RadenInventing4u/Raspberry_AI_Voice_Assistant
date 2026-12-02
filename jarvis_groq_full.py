import os
import json
import time
import math
import threading
import subprocess
from datetime import datetime
from zoneinfo import ZoneInfo
import requests
import speech_recognition as sr
from gtts import gTTS
from ddgs import DDGS
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL_NAME = "openai/gpt-oss-120b"
MIC_INDEX = 1
BT_MAC = os.getenv("BT_MAC", "XX:XX:XX:XX:XX:XX")

SIAP_MP3 = os.path.join(BASE_DIR, "siap.mp3")
PROSES_MP3 = os.path.join(BASE_DIR, "proses.mp3")
RESPON_MP3 = os.path.join(BASE_DIR, "respon.mp3")

audio_lock = threading.Lock()
riwayat_chat = []  # Menyimpan 3 putaran percakapan terakhir agar obrolan nyambung

# Koneksi HTTP persisten (keep-alive) agar tidak mengulang handshake TLS tiap pertanyaan
groq_session = requests.Session()
if GROQ_API_KEY:
    groq_session.headers.update({
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    })


def siapkan_indikator_suara():
    """Membuat file MP3 indikator ('Siap' & 'Oke') sekali saja di folder proyek."""
    indikator = [
        (SIAP_MP3, "Siap"),
        (PROSES_MP3, "Oke")
    ]
    for path_file, kata in indikator:
        if not os.path.exists(path_file):
            try:
                tts = gTTS(text=kata, lang='id', slow=False)
                tts.save(path_file)
            except Exception as e:
                print(f"[Peringatan Indikator]: {e}")


def bunyikan_indikator(path_mp3):
    """Memutar indikator lewat mpg123 -o pulse dengan pengunci jalur audio."""
    if os.path.exists(path_mp3):
        with audio_lock:
            os.system(f"mpg123 -o pulse '{path_mp3}' > /dev/null 2>&1")


def sambungkan_bluetooth():
    if not BT_MAC:
        return
    """Menyambungkan speaker Bluetooth secara otomatis saat booting."""
    print("[Sistem]: Menghubungkan ke speaker Bluetooth...")
    for _ in range(5):
        res = subprocess.run(
            ["bluetoothctl", "connect", BT_MAC],
            capture_output=True, text=True
        )
        if "Connection successful" in res.stdout or "Connected: yes" in res.stdout:
            print("[Sistem]: Speaker Bluetooth terhubung.")
            time.sleep(1.5)
            return True
        time.sleep(2)
    print("[Peringatan]: Speaker Bluetooth belum terhubung.")
    return False


def bicara(teks):
    """Sintesis suara Bahasa Indonesia via gTTS dan output ke Bluetooth."""
    if not teks or not teks.strip():
        teks = "Maaf, saya tidak mendapatkan jawaban dari server."
    print(f"\n[JARVIS]: {teks}\n")
    with audio_lock:
        try:
            tts = gTTS(text=teks, lang='id', slow=False)
            tts.save(RESPON_MP3)
            os.system(f"mpg123 -o pulse '{RESPON_MP3}' > /dev/null 2>&1")
            if os.path.exists(RESPON_MP3):
                os.remove(RESPON_MP3)
        except Exception as e:
            print(f"[Error Audio]: {e}")


def cari_mic_usb():
    """Mencari nomor indeks mikrofon USB (AB13X) secara otomatis berdasarkan nama."""
    daftar_mic = sr.Microphone.list_microphone_names()
    for idx, nama in enumerate(daftar_mic):
        if "ab13x" in nama.lower() or "usb audio" in nama.lower():
            print(f"[Sistem]: Mikrofon USB ditemukan pada indeks {idx} -> '{nama}'")
            return idx
    print("[Peringatan]: Mikrofon USB tidak ditemukan berdasarkan nama, memakai indeks 1.")
    return 1


def dengarkan(recognizer, source, sistem_aktif=True):
    """
    Menggunakan stream mikrofon yang sudah terbuka agar bebas jeda inisialisasi ALSA.
    """
    recognizer.pause_threshold = 0.55 if sistem_aktif else 0.5
    recognizer.non_speaking_duration = 0.3
    recognizer.phrase_threshold = 0.2

    if sistem_aktif:
        bunyikan_indikator(SIAP_MP3)
        print(f"[Mikrofon]: Silakan bicara sekarang (mic={MIC_INDEX})...")

    try:
        batas_rekam = 25 if sistem_aktif else 4
        audio = recognizer.listen(source, timeout=8, phrase_time_limit=batas_rekam)

        if sistem_aktif:
            threading.Thread(target=bunyikan_indikator, args=(PROSES_MP3,), daemon=True).start()
            print("[Sistem]: Mengenali suara...")

        teks = recognizer.recognize_google(audio, language="id-ID")
        print(f"[Kamu {'(Aktif)' if sistem_aktif else '(Siaga)'}]: {teks}")
        return teks
    except sr.WaitTimeoutError:
        return ""
    except sr.UnknownValueError:
        return ""
    except sr.RequestError as e:
        print(f"[Error STT]: {e}")
        time.sleep(1.5)
        return ""


# ==============================================================================
# KUMPULAN AGENT TOOLS (HARIAN & TEKNIK ELEKTRO)
# ==============================================================================

def cek_cuaca(kota):
    print(f"[Agent Tool]: Mengambil telemetri cuaca untuk kota -> '{kota}'...")
    try:
        url = f"https://wttr.in/{kota}?format=%C,+suhu+%t,+kelembapan+%h,+kecepatan+angin+%w&lang=id"
        res = requests.get(url, timeout=8)
        if res.status_code == 200 and "Unknown location" not in res.text:
            return f"Data cuaca saat ini di {kota}: {res.text.strip()}"
        return f"Data cuaca untuk wilayah {kota} tidak ditemukan."
    except Exception as e:
        return f"Gagal menghubungi server cuaca: {str(e)}"


def cek_harga_kripto(koin="bitcoin"):
    koin_id = koin.lower().strip()
    alias = {
        "btc": "bitcoin", "eth": "ethereum", "sol": "solana",
        "bnb": "binancecoin", "xrp": "ripple", "doge": "dogecoin"
    }
    koin_id = alias.get(koin_id, koin_id)
    print(f"[Agent Tool]: Mengambil harga pasar real-time untuk '{koin_id}'...")
    try:
        url = f"https://api.coingecko.com/api/v3/simple/price?ids={koin_id}&vs_currencies=usd,idr"
        res = requests.get(url, timeout=8)
        res.raise_for_status()
        data = res.json()
        if koin_id in data:
            usd = data[koin_id].get("usd")
            idr = data[koin_id].get("idr")
            return f"Harga real-time {koin_id.upper()} saat ini adalah {usd:,.2f} Dolar AS atau sekitar Rp {idr:,.0f} Rupiah."
        return f"Data harga untuk koin '{koin}' tidak ditemukan."
    except Exception as e:
        return f"Gagal mengambil data pasar kripto: {str(e)}"


def konversi_kurs(jumlah=1.0, dari="USD", ke="IDR"):
    dari = dari.upper().strip()
    ke = ke.upper().strip()
    print(f"[Agent Tool]: Mengonversi {jumlah} {dari} ke {ke}...")
    try:
        url = f"https://open.er-api.com/v6/latest/{dari}"
        res = requests.get(url, timeout=8)
        res.raise_for_status()
        rates = res.json().get("rates", {})
        if ke in rates:
            hasil = float(jumlah) * rates[ke]
            return f"{jumlah:g} {dari} saat ini setara dengan {hasil:,.2f} {ke}."
        return f"Kode mata uang {ke} tidak ditemukan."
    except Exception as e:
        return f"Gagal mengambil data kurs: {str(e)}"


def cek_waktu():
    print("[Agent Tool]: Mengecek waktu lokal WIB...")
    sekarang = datetime.now(ZoneInfo("Asia/Jakarta"))
    hari_list = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
    bulan_list = [
        "", "Januari", "Februari", "Maret", "April", "Mei", "Juni",
        "Juli", "Agustus", "September", "Oktober", "November", "Desember"
    ]
    hari = hari_list[sekarang.weekday()]
    bulan = bulan_list[sekarang.month]
    return f"Sekarang hari {hari}, tanggal {sekarang.day} {bulan} {sekarang.year}, pukul {sekarang.strftime('%H:%M')} WIB."


def pasang_timer(menit, keterangan="Timer selesai"):
    try:
        detik = float(menit) * 60
        if detik <= 0:
            return "Durasi timer harus lebih dari nol."
        print(f"[Agent Tool]: Memasang timer {menit} menit -> '{keterangan}'")

        def bunyikan_alarm():
            bicara(f"Perhatian, pengingat waktu {menit:g} menit untuk {keterangan} sudah selesai.")

        t = threading.Timer(detik, bunyikan_alarm)
        t.daemon = True
        t.start()
        return f"Timer selama {menit:g} menit untuk {keterangan} berhasil dipasang."
    except Exception as e:
        return f"Gagal memasang timer: {e}"


def cek_status_raspberry():
    print("[Agent Tool]: Membaca telemetri perangkat keras Raspberry Pi...")
    try:
        with open("/sys/class/thermal/thermal_zone0/temp", "r") as f:
            suhu_c = int(f.read().strip()) / 1000.0
    except Exception:
        suhu_c = 0.0

    try:
        ip_out = subprocess.check_output(["hostname", "-I"], text=True).strip()
        ip_lokal = ip_out.split()[0] if ip_out else "tidak terhubung"
    except Exception:
        ip_lokal = "tidak diketahui"

    try:
        with open("/proc/meminfo", "r") as f:
            lines = f.readlines()
        mem_total = int(lines[0].split()[1]) / 1024
        mem_avail = int(lines[2].split()[1]) / 1024
        mem_used_pct = ((mem_total - mem_avail) / mem_total) * 100
    except Exception:
        mem_used_pct = 0.0

    return (
        f"Suhu prosesor Raspberry Pi saat ini {suhu_c:.1f} derajat Celcius, "
        f"penggunaan RAM {mem_used_pct:.0f} persen, dan alamat IP lokal jaringan adalah {ip_lokal}."
    )


def hitung_teknik_elektro(
    jenis_perhitungan,
    vin=0.0, r1=0.0, r2=0.0,
    daya_watt=0.0, tegangan_volt=220.0, fasa=1, cos_phi=0.85,
    warna_gelang="",
    v_sumber=5.0, v_led=2.0, i_led_ma=15.0
):
    print(f"[Agent Tool]: Menghitung parameter Teknik Elektro -> '{jenis_perhitungan}'...")
    jenis = jenis_perhitungan.lower().strip()

    if jenis == "pembagi_tegangan":
        if (r1 + r2) <= 0:
            return "Nilai resistor R1 dan R2 harus lebih besar dari nol."
        vout = vin * (r2 / (r1 + r2))
        catatan = (
            "Aman untuk pin ADC atau GPIO 3,3 Volt ESP32 dan Raspberry Pi."
            if vout <= 3.3
            else "Peringatan, tegangan keluaran melebihi 3,3 Volt, tidak aman langsung ke pin mikrokontroler 3,3 Volt."
        )
        return f"Tegangan keluaran pembagi tegangan adalah {vout:.2f} Volt. {catatan}"

    elif jenis == "arus_daya":
        if tegangan_volt <= 0 or cos_phi <= 0:
            return "Tegangan dan faktor daya harus lebih besar dari nol."
        if int(fasa) == 3:
            arus = daya_watt / (math.sqrt(3) * tegangan_volt * cos_phi)
            jenis_sistem = "3 fasa"
        else:
            arus = daya_watt / (tegangan_volt * cos_phi)
            jenis_sistem = "1 fasa"

        standar_mcb = [2, 4, 6, 10, 16, 20, 25, 32, 40, 50, 63]
        mcb_saran = next((m for m in standar_mcb if m >= arus * 1.15), "di atas 63")
        return (
            f"Arus beban {jenis_sistem} untuk daya {daya_watt:g} Watt pada tegangan {tegangan_volt:g} Volt "
            f"dengan faktor daya {cos_phi} adalah {arus:.2f} Ampere. Rekomendasi pengaman MCB terdekat adalah {mcb_saran} Ampere."
        )

    elif jenis == "resistor_led":
        if i_led_ma <= 0 or v_sumber <= v_led:
            return "Tegangan sumber harus lebih besar dari tegangan kerja LED."
        r_ohm = (v_sumber - v_led) / (i_led_ma / 1000.0)
        return f"Nilai resistor seri yang dibutuhkan untuk LED adalah sekitar {r_ohm:.0f} Ohm."

    elif jenis == "kode_warna_resistor":
        peta_angka = {
            "hitam": 0, "coklat": 1, "cokelat": 1, "merah": 2, "oranye": 3, "jingga": 3,
            "kuning": 4, "hijau": 5, "biru": 6, "ungu": 7, "abu": 8, "abu-abu": 8, "putih": 9
        }
        peta_pengali = {
            "hitam": 1, "coklat": 10, "cokelat": 10, "merah": 100, "oranye": 1000, "jingga": 1000,
            "kuning": 10000, "hijau": 100000, "biru": 1000000, "emas": 0.1, "perak": 0.01
        }
        peta_toleransi = {
            "coklat": "1 persen", "cokelat": "1 persen", "merah": "2 persen",
            "emas": "5 persen", "perak": "10 persen"
        }
        kata = [
            w.strip(" ,.-")
            for w in warna_gelang.lower().split()
            if w.strip(" ,.-") in {**peta_angka, **peta_pengali, **peta_toleransi}
        ]
        if len(kata) < 3:
            return "Sebutkan minimal tiga sampai empat warna gelang resistor secara berurutan."
        d1 = peta_angka.get(kata[0], 0)
        d2 = peta_angka.get(kata[1], 0)
        mul = peta_pengali.get(kata[2], 1)
        tol = peta_toleransi.get(kata[3], "5 persen") if len(kata) >= 4 else "20 persen"
        nilai = (d1 * 10 + d2) * mul
        if nilai >= 1_000_000:
            teks_nilai = f"{nilai / 1_000_000:g} Mega Ohm"
        elif nilai >= 1_000:
            teks_nilai = f"{nilai / 1_000:g} Kilo Ohm"
        else:
            teks_nilai = f"{nilai:g} Ohm"
        return f"Nilai resistor tersebut adalah {teks_nilai} dengan toleransi {tol}."

    return "Jenis perhitungan teknik elektro tidak dikenali."


def cari_di_internet(kata_kunci):
    print(f"[Agent Tool]: Mencari informasi terbaru di web -> '{kata_kunci}'...")
    try:
        hasil_teks = []
        with DDGS() as ddgs:
            try:
                results = list(ddgs.text(kata_kunci, region='id-id', timelimit='m', max_results=3))
            except TypeError:
                results = list(ddgs.text(kata_kunci, region='id-id', max_results=3))
            for r in results:
                hasil_teks.append(f"Judul: {r.get('title')}\nRingkasan: {r.get('body')}")
        if not hasil_teks:
            return "Tidak ditemukan hasil pencarian yang relevan."
        return "\n\n".join(hasil_teks)
    except Exception as e:
        return f"Gagal mengakses mesin pencari: {str(e)}"


# ==============================================================================
# SKEMA TOOLS UNTUK GROQ API
# ==============================================================================

tools_schema = [
    {
        "type": "function",
        "function": {
            "name": "cek_cuaca",
            "description": "Mengecek kondisi cuaca, suhu, atau kelembapan terkini di suatu kota.",
            "parameters": {
                "type": "object",
                "properties": {
                    "kota": {"type": "string", "description": "Nama kota, contoh: Serang, Jakarta, Bandung."}
                },
                "required": ["kota"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "cek_harga_kripto",
            "description": "Mengecek harga real-time Bitcoin, Ethereum, Solana, atau aset kripto lainnya dalam USD dan Rupiah.",
            "parameters": {
                "type": "object",
                "properties": {
                    "koin": {"type": "string", "description": "Nama koin huruf kecil, contoh: bitcoin, ethereum, solana."}
                },
                "required": ["koin"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "konversi_kurs",
            "description": "Mengonversi nilai mata uang asing ke Rupiah atau sebaliknya secara real-time.",
            "parameters": {
                "type": "object",
                "properties": {
                    "jumlah": {"type": "number", "description": "Nominal uang yang ingin dikonversi."},
                    "dari": {"type": "string", "description": "Kode mata uang asal 3 huruf, contoh: USD, JPY, CNY, EUR."},
                    "ke": {"type": "string", "description": "Kode mata uang tujuan 3 huruf, default IDR."}
                },
                "required": ["jumlah", "dari", "ke"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "cek_waktu",
            "description": "Mengecek jam, hari, dan tanggal saat ini di zona waktu Indonesia Barat (WIB).",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "pasang_timer",
            "description": "Memasang timer atau pengingat hitung mundur dalam satuan menit.",
            "parameters": {
                "type": "object",
                "properties": {
                    "menit": {"type": "number", "description": "Durasi waktu dalam menit."},
                    "keterangan": {"type": "string", "description": "Label pengingat, misalnya solder, istirahat, atau kuliah."}
                },
                "required": ["menit"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "cek_status_raspberry",
            "description": "Mengecek suhu prosesor CPU, penggunaan memori RAM, dan alamat IP Wi-Fi Raspberry Pi.",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "hitung_teknik_elektro",
            "description": (
                "Kalkulator presisi untuk teknik elektro: pembagi tegangan (pembagi_tegangan), "
                "arus daya 1-fasa atau 3-fasa beserta rekomendasi MCB (arus_daya), "
                "resistor seri LED (resistor_led), dan pembacaan kode warna resistor (kode_warna_resistor)."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "jenis_perhitungan": {
                        "type": "string",
                        "enum": ["pembagi_tegangan", "arus_daya", "resistor_led", "kode_warna_resistor"]
                    },
                    "vin": {"type": "number", "description": "Tegangan input pembagi tegangan (Volt)."},
                    "r1": {"type": "number", "description": "Resistor atas R1 (Ohm)."},
                    "r2": {"type": "number", "description": "Resistor bawah R2 (Ohm)."},
                    "daya_watt": {"type": "number", "description": "Daya beban aktif dalam Watt."},
                    "tegangan_volt": {"type": "number", "description": "Tegangan sistem dalam Volt (220 untuk 1 fasa, 380 untuk 3 fasa)."},
                    "fasa": {"type": "integer", "description": "Jumlah fasa: 1 atau 3."},
                    "cos_phi": {"type": "number", "description": "Faktor daya beban, default 0.85."},
                    "warna_gelang": {"type": "string", "description": "Urutan warna gelang resistor, contoh: merah merah coklat emas."},
                    "v_sumber": {"type": "number", "description": "Tegangan sumber untuk rangkaian LED (Volt)."},
                    "v_led": {"type": "number", "description": "Tegangan maju LED (Volt), default 2.0."},
                    "i_led_ma": {"type": "number", "description": "Arus kerja LED dalam miliampere, default 15."}
                },
                "required": ["jenis_perhitungan"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "cari_di_internet",
            "description": "Mencari berita terbaru atau informasi umum terkini di internet.",
            "parameters": {
                "type": "object",
                "properties": {
                    "kata_kunci": {"type": "string", "description": "Kata kunci pencarian spesifik."}
                },
                "required": ["kata_kunci"]
            }
        }
    }
]


def tanya_agent(pertanyaan):
    global riwayat_chat
    if not GROQ_API_KEY:
        return "API Key Groq belum terbaca dari file dot env."

    system_prompt = {
        "role": "system",
        "content": (
            "Kamu adalah JARVIS, asisten AI cerdas berbahasa Indonesia yang membantu aktivitas harian dan kebutuhan teknis Teknik Elektro. "
            "Jawab selalu dengan singkat, padat, akurat, dan natural dalam 1 sampai 3 kalimat tanpa simbol markdown atau rumus berantakan karena jawabanmu akan dibacakan menjadi suara."
        )
    }

    messages = [system_prompt] + riwayat_chat + [{"role": "user", "content": pertanyaan}]

    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "tools": tools_schema,
        "tool_choice": "auto",
        "temperature": 0.3,
        "reasoning_effort": "low", "max_tokens": 250
    }

    try:
        res = groq_session.post(GROQ_URL, json=payload, timeout=15)
        res.raise_for_status()
        response_msg = res.json()["choices"][0]["message"]

        if response_msg.get("tool_calls"):
            messages.append(response_msg)
            for tool in response_msg["tool_calls"]:
                tool_id = tool["id"]
                nama_fungsi = tool["function"]["name"]
                raw_args = tool["function"]["arguments"]
                args = json.loads(raw_args) if isinstance(raw_args, str) else raw_args

                if nama_fungsi == "cek_cuaca":
                    hasil_tool = cek_cuaca(args.get("kota", "Serang"))
                elif nama_fungsi == "cek_harga_kripto":
                    hasil_tool = cek_harga_kripto(args.get("koin", "bitcoin"))
                elif nama_fungsi == "konversi_kurs":
                    hasil_tool = konversi_kurs(args.get("jumlah", 1), args.get("dari", "USD"), args.get("ke", "IDR"))
                elif nama_fungsi == "cek_waktu":
                    hasil_tool = cek_waktu()
                elif nama_fungsi == "pasang_timer":
                    hasil_tool = pasang_timer(args.get("menit", 1), args.get("keterangan", "pengingat"))
                elif nama_fungsi == "cek_status_raspberry":
                    hasil_tool = cek_status_raspberry()
                elif nama_fungsi == "hitung_teknik_elektro":
                    hasil_tool = hitung_teknik_elektro(**args)
                elif nama_fungsi == "cari_di_internet":
                    hasil_tool = cari_di_internet(args.get("kata_kunci", pertanyaan))
                else:
                    hasil_tool = "Alat tidak dikenali."

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_id,
                    "name": nama_fungsi,
                    "content": hasil_tool
                })

            payload_akhir = {
                "model": MODEL_NAME,
                "messages": messages,
                "temperature": 0.3,
                "reasoning_effort": "low", "max_tokens": 250
            }
            res_akhir = groq_session.post(GROQ_URL, json=payload_akhir, timeout=15)
            res_akhir.raise_for_status()
            msg_akhir = res_akhir.json()["choices"][0]["message"]
            jawaban_akhir = (msg_akhir.get("content") or "").strip()
        else:
            jawaban_akhir = (response_msg.get("content") or "").strip()

        if not jawaban_akhir:
            return "Maaf, datanya sudah diproses tetapi gagal dirangkum menjadi kalimat."

        riwayat_chat.append({"role": "user", "content": pertanyaan})
        riwayat_chat.append({"role": "assistant", "content": jawaban_akhir})
        riwayat_chat = riwayat_chat[-6:]

        return jawaban_akhir

    except Exception as e:
        return f"Terjadi kendala koneksi ke server AI: {e}"


# ==============================================================================
# LOOP UTAMA & KENDALI STATUS SISTEM
# ==============================================================================

if __name__ == "__main__":
    siapkan_indikator_suara()
    sambungkan_bluetooth()
    MIC_INDEX = cari_mic_usb()

    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 180
    recognizer.dynamic_energy_threshold = False

    bicara("Sistem mandiri J A R V I S aktif. Bicara setelah kata siap.")

    sistem_aktif = True

    # Buka jalur mikrofon SEKALI di luar loop agar bebas jeda inisialisasi ALSA berulang
    with sr.Microphone(device_index=MIC_INDEX) as source:
        while True:
            try:
                perintah_suara = dengarkan(recognizer, source, sistem_aktif=sistem_aktif)
                if not perintah_suara:
                    continue

                teks_lower = perintah_suara.lower().replace("system", "sistem").replace("system", "sistem")

                # 1. KONDISI DIJEDA (MODE SIAGA SENYAP)
                if not sistem_aktif:
                    if any(kunci in teks_lower for kunci in [
                        "nyalakan sistem", "aktifkan sistem", "hidupkan sistem",
                        "halo jarvis", "halo jarfis", "halo servis",
                        "jarvis bangun", "jarvis aktif", "bangun", "jarvis", "jarfis"
                    ]):
                        print(f"[Sistem]: Perintah aktivasi diterima -> '{perintah_suara}'")
                        sistem_aktif = True
                        bicara("Sistem kembali aktif. Bicara setelah kata siap.")
                    continue

                # 2. MASUK MODE JEDA / NONAKTIFKAN PENDENGARAN (PI TETAP MENYALA)
                if any(kunci in teks_lower for kunci in [
                    "matikan sistem", "nonaktifkan sistem", "jeda sistem",
                    "mode jeda", "diam dulu", "mode tidur", "istirahat dulu"
                ]):
                    sistem_aktif = False
                    riwayat_chat.clear()
                    bicara("Sistem dijeda.")
                    continue

                # 3. BATALKAN KALIMAT YANG SALAH UCAP
                if "batal" in teks_lower or "ulang" in teks_lower:
                    threading.Thread(target=bunyikan_indikator, args=(PROSES_MP3,), daemon=True).start()
                    continue

                # 4. HAPUS MEMORI OBROLAN SEBELUMNYA
                if "hapus ingatan" in teks_lower or "reset obrolan" in teks_lower:
                    riwayat_chat.clear()
                    bicara("Riwayat percakapan sudah dibersihkan.")
                    continue

                # 5. MATIKAN DAYA RASPBERRY PI SEPENUHNYA (SAFE SHUTDOWN)
                if "matikan raspberry" in teks_lower or "matikan perangkat" in teks_lower:
                    bicara("Baik, mematikan sistem daya Raspberry Pi sekarang. Tunggu sepuluh detik sebelum mencabut kabel.")
                    os.system("sudo shutdown -h now")
                    break

                jawaban = tanya_agent(perintah_suara)
                bicara(jawaban)
            except KeyboardInterrupt:
                print("\n[Sistem]: Mematikan JARVIS.")
                break