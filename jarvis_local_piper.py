import os
import subprocess
import requests

# Konfigurasi Port Forwarding SSH ke Laptop
OLLAMA_URL = "http://localhost:11435/api/generate"

# Jalur Mesin Piper dan Model Suara
PIPER_BIN = "/home/raspberrypi/AI_Voice_Assistant_Project/piper_tts/piper/piper"
PIPER_MODEL = "/home/raspberrypi/AI_Voice_Assistant_Project/piper_tts/suara.onnx"

def bicara(teks):
    """Sintesis suara offline via Piper TTS dan diputar ke Card 2."""
    print(f"\n[JARVIS]: {teks}\n")
    file_wav = "respon.wav"
    
    try:
        subprocess.run(
            [PIPER_BIN, "--model", PIPER_MODEL, "--output_file", file_wav],
            input=teks.encode("utf-8"),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        
        if os.path.exists(file_wav):
            subprocess.run(
                ["aplay", "-D", "plughw:2,0", file_wav],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            os.remove(file_wav)
            
    except Exception as e:
        print(f"[Error Audio]: {e}")

def tanya_qwen(pertanyaan):
    prompt_sistem = (
        "You are JARVIS, an intelligent, concise offline AI assistant. "
        "Answer strictly in 1 or 2 concise English sentences without markdown or bullet points."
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
        return f"Gagal menghubungi server laptop: {e}"

if __name__ == "__main__":
    print("[JARVIS]: Sistem Piper TTS offline siap digunakan.")
    bicara("All systems operational. Jarvis is ready.")
    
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