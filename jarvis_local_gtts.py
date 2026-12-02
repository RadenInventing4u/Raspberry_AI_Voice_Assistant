import os
import requests
from gtts import gTTS

OLLAMA_URL = "http://localhost:11435/api/generate"

def bicara(teks):
    """Sintesis suara Bahasa Indonesia via Google TTS (perlu internet)."""
    print(f"\n[JARVIS]: {teks}\n")
    try:
        tts = gTTS(text=teks, lang='id', slow=False)
        tts.save("respon.mp3")
        os.system("mpg123 -o pulse respon.mp3")
        if os.path.exists("respon.mp3"):
            os.remove("respon.mp3")
    except Exception as e:
        print(f"[Error Audio gTTS]: {e}")

def tanya_qwen(pertanyaan):
    prompt_sistem = (
        "Kamu adalah JARVIS, asisten virtual cerdas yang responsif. "
        "Jawab selalu dalam 1 sampai 2 kalimat pendek bahasa Indonesia, padat, tanpa simbol markdown."
    )
    
    payload = {
        "model": "qwen2.5:7b",
        "prompt": f"{prompt_sistem}\n\nUser: {pertanyaan}\nJARVIS:",
        "stream": False,
        "options": {
            "num_ctx": 1024,
            "num_predict": 70
        }
    }
    
    try:
        print("[Sistem]: Meminta respon dari Qwen lokal laptop...")
        res = requests.post(OLLAMA_URL, json=payload, timeout=60)
        if res.status_code == 200:
            return res.json().get("response", "").strip()
        return f"Error: status {res.status_code}"
    except requests.exceptions.RequestException as e:
        return f"Gagal menghubungi laptop: {e}"

if __name__ == "__main__":
    print("[JARVIS]: Mode gTTS Bahasa Indonesia aktif.")
    bicara("Sistem lokal Jarvis siap digunakan.")
    
    while True:
        try:
            user_input = input("Kamu (Ketik teks / Ctrl+C untuk keluar): ").strip()
            if not user_input:
                continue
                
            jawaban = tanya_qwen(user_input)
            bicara(jawaban)
            
        except KeyboardInterrupt:
            print("\n[Sistem]: Mematikan Jarvis.")
            break