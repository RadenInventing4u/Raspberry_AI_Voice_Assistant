import os
import requests
from gtts import gTTS
from ddgs import DDGS

OLLAMA_URL = "http://localhost:11435/api/chat"
MODEL_NAME = "qwen2.5:7b"

def bicara(teks):
    """Sintesis suara Bahasa Indonesia via gTTS dan output ke Bluetooth (PulseAudio)."""
    print(f"\n[JARVIS]: {teks}\n")
    try:
        tts = gTTS(text=teks, lang='id', slow=False)
        tts.save("respon.mp3")
        os.system("mpg123 -o pulse respon.mp3 > /dev/null 2>&1")
        if os.path.exists("respon.mp3"):
            os.remove("respon.mp3")
    except Exception as e:
        print(f"[Error Audio]: {e}")

def cek_cuaca(kota):
    """Mengambil data cuaca real-time yang bersih dari server meteorologi."""
    print(f"[Agent Tool]: Mengambil telemetri cuaca untuk kota -> '{kota}'...")
    try:
        url = f"https://wttr.in/{kota}?format=%C,+suhu+%t,+kelembapan+%h,+kecepatan+angin+%w&lang=id"
        res = requests.get(url, timeout=10)
        if res.status_code == 200 and "Unknown location" not in res.text:
            return f"Data cuaca saat ini di {kota}: {res.text.strip()}"
        return f"Data cuaca untuk wilayah {kota} tidak ditemukan."
    except Exception as e:
        return f"Gagal menghubungi server cuaca: {str(e)}"

def cari_di_internet(kata_kunci):
    """Mencari informasi umum, berita, atau fakta terkini di web."""
    print(f"[Agent Tool]: Mencari informasi di web -> '{kata_kunci}'...")
    try:
        hasil_teks = []
        with DDGS() as ddgs:
            results = list(ddgs.text(kata_kunci, region='id-id', max_results=3))
            for r in results:
                hasil_teks.append(f"Judul: {r.get('title')}\nRingkasan: {r.get('body')}")
        
        if not hasil_teks:
            return "Tidak ditemukan hasil pencarian yang relevan."
        return "\n\n".join(hasil_teks)
    except Exception as e:
        return f"Gagal mengakses mesin pencari: {str(e)}"

tools_schema = [
    {
        "type": "function",
        "function": {
            "name": "cek_cuaca",
            "description": "Gunakan alat ini khusus untuk mengecek kondisi cuaca, suhu, atau kelembapan terkini di suatu kota.",
            "parameters": {
                "type": "object",
                "properties": {
                    "kota": {
                        "type": "string",
                        "description": "Nama kota saja, contoh: Serang, Jakarta, Cilegon, Bandung."
                    }
                },
                "required": ["kota"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "cari_di_internet",
            "description": "Gunakan alat ini untuk mencari berita terbaru, harga barang, kurs mata uang, atau informasi terkini lainnya di internet.",
            "parameters": {
                "type": "object",
                "properties": {
                    "kata_kunci": {
                        "type": "string",
                        "description": "Kata kunci pencarian dalam Bahasa Indonesia atau Inggris yang spesifik."
                    }
                },
                "required": ["kata_kunci"]
            }
        }
    }
]

def tanya_agent(pertanyaan):
    messages = [
        {
            "role": "system",
            "content": (
                "Kamu adalah JARVIS, asisten AI cerdas berbahasa Indonesia. "
                "Jawab selalu dengan singkat, padat, dan natural dalam 1 sampai 3 kalimat tanpa simbol markdown (seperti bintang atau pagar) karena jawabanmu akan dibacakan menjadi suara."
            )
        },
        {"role": "user", "content": pertanyaan}
    ]

    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "tools": tools_schema,
        "stream": False
    }

    try:
        res = requests.post(OLLAMA_URL, json=payload, timeout=120)
        res.raise_for_status()
        response_msg = res.json().get("message", {})

        if response_msg.get("tool_calls"):
            messages.append(response_msg)
            
            for tool in response_msg["tool_calls"]:
                nama_fungsi = tool["function"]["name"]
                args = tool["function"]["arguments"]
                
                if nama_fungsi == "cek_cuaca":
                    kota = args.get("kota", "Serang")
                    hasil_tool = cek_cuaca(kota)
                elif nama_fungsi == "cari_di_internet":
                    kata_kunci = args.get("kata_kunci", pertanyaan)
                    hasil_tool = cari_di_internet(kata_kunci)
                else:
                    hasil_tool = "Alat tidak dikenali."
                
                messages.append({
                    "role": "tool",
                    "content": hasil_tool
                })

            payload_akhir = {
                "model": MODEL_NAME,
                "messages": messages,
                "stream": False
            }
            res_akhir = requests.post(OLLAMA_URL, json=payload_akhir, timeout=120)
            res_akhir.raise_for_status()
            return res_akhir.json()["message"]["content"]

        return response_msg.get("content", "Maaf, saya tidak mendapat respons.")

    except Exception as e:
        return f"Terjadi kendala koneksi ke otak AI: {e}"

if __name__ == "__main__":
    bicara("Sistem Agen J A R V I S dengan sensor cuaca dan akses internet siap digunakan.")
    while True:
        try:
            user_input = input("Kamu (Ketik perintah / Ctrl+C keluar): ")
            if not user_input.strip():
                continue
            print("[Sistem]: Menganalisis permintaan...")
            jawaban = tanya_agent(user_input)
            bicara(jawaban)
        except KeyboardInterrupt:
            print("\n[Sistem]: Mematikan JARVIS.")
            break