import os
from gtts import gTTS

def bicara(teks):
    print(f"[JARVIS]: {teks}")
    # 1. Ubah teks menjadi file audio MP3 (Bahasa Indonesia)
    tts = gTTS(text=teks, lang='id', slow=False)
    tts.save("suara_ai.mp3")
    
    # 2. Putar file MP3 langsung diarahkan ke Card 2 (Jack 3.5mm Pi)
    os.system("mpg123 -a hw:2,0 suara_ai.mp3 > /dev/null 2>&1")
    
    # 3. Bersihkan file sementara
    if os.path.exists("suara_ai.mp3"):
        os.remove("suara_ai.mp3")

if __name__ == "__main__":
    pesan = "Sistem audio Raspberry Pi 4 berhasil diaktifkan. Halo Mas Amba, ada yang bisa saya bantu?"
    bicara(pesan)