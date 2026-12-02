import os
from dotenv import load_dotenv
from google import genai
from gtts import gTTS

# 1. Inisialisasi API Key dari file .env
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("[Error]: GEMINI_API_KEY belum disetel di file .env!")
    exit(1)

# Inisialisasi klien Gemini
client = genai.Client(api_key=api_key)

def bicara(teks):
    """Mengubah respons teks menjadi output audio langsung ke jack 3.5mm Pi"""
    print(f"\n[JARVIS]: {teks}\n")
    tts = gTTS(text=teks, lang='id', slow=False)
    tts.save("respon.mp3")
    
    # Putar langsung ke Card 2 (Port Analog 3.5mm Raspberry Pi)
    os.system("mpg123 -a hw:2,0 respon.mp3 > /dev/null 2>&1")
    
    if os.path.exists("respon.mp3"):
        os.remove("respon.mp3")

def tanya_gemini(pertanyaan):
    """Mengirim prompt ke model Gemini 3.8 Flash dan menerima jawaban ringkas"""
    prompt_sistem = (
        "Kamu adalah JARVIS, asisten suara berbasis Raspberry Pi 4. "
        "Jawab pertanyaan pengguna dalam Bahasa Indonesia secara ringkas, padat, santun, "
        "dan langsung ke inti masalah (maksimal 2-3 kalimat). "
        "DILARANG KERAS menggunakan simbol markdown seperti tanda bintang (*), tanda pagar (#), "
        "atau poin-poin angka, karena teks ini langsung dibacakan oleh modul suara vokal."
    )
    
    try:
        response = client.models.generate_content(
            model='gemini-3.8-flash',
            contents=pertanyaan,
            config=genai.types.GenerateContentConfig(
                system_instruction=prompt_sistem,
                temperature=0.7,
            )
        )
        return response.text
    except Exception as e:
        return f"Maaf, ada kendala koneksi ke server: {e}"

if __name__ == "__main__":
    pesan_awal = "Sistem cerdas Jarvis siap beroperasi. Silakan ajukan pertanyaanmu."
    bicara(pesan_awal)
    
    # Loop interaksi simulasi input suara via terminal
    while True:
        try:
            user_input = input("Kamu (Ketik teks / Ctrl+C untuk keluar): ")
            if not user_input.strip():
                continue
            
            print("[Sistem]: Mengirim data ke Gemini API...")
            jawaban = tanya_gemini(user_input)
            bicara(jawaban)
            
        except KeyboardInterrupt:
            print("\n[Sistem]: Mematikan sistem Jarvis. Sampai jumpa!")
            break