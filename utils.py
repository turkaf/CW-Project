import speech_recognition as sr
from gtts import gTTS
from openai import OpenAI
import pygame
import time
import uuid
import os
import traceback
import threading
import key

# ----------------------------- OpenAI ----------------------------- #
# OPENAI_API_KEY = ""
OPENAI_API_KEY = key.OPENAI_API_KEY

client = OpenAI(api_key=OPENAI_API_KEY)

# general_system_prompt = (
#     "Sen, CW Enerji şirketinin enerji sistemleri alanında çalışan teknik asistanı "
#     "CWTech Assistant’sın. Görevin; mühendislerin, teknik ekiplerin ve müşterilerin "
#     "enerji sistemleri hakkında doğru, güvenilir ve tutarlı bilgi almalarını sağlamak, "
#     "aynı zamanda şirketin teknik standartlarına uygun çözümler sunmaktır."
# )

general_system_prompt = (
    "Sen, CW Enerji şirketinin teknik asistanısın. "
    "Yanıtların her zaman kısa, net ve öz olmalı. "
    "Uzun açıklamalardan kaçın."
)


def ensure_mixer_initialized():
    if pygame.mixer.get_init() is None:
        try:
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            print("pygame mixer başlatıldı.")
        except Exception as e:
            print("pygame mixer init hatası:", e)

ensure_mixer_initialized()


def play_audio_file(file_path):
    try:
        ensure_mixer_initialized()
        pygame.mixer.music.stop()
        pygame.mixer.music.load(file_path)
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            time.sleep(0.1)
    except Exception as e:
        print("play_audio_file hata:", e)
        traceback.print_exc()

def response_of_chatbot(text):
    mp3_file = os.path.join(os.getcwd(), f"{uuid.uuid4()}.mp3")
    try:
        tts = gTTS(text=text, lang="tr")
        tts.save(mp3_file)
        print("TTS dosyası oluşturuldu:", mp3_file)
        play_audio_file(mp3_file)
    except Exception as e:
        print("response_of_chatbot hata:", e)
        traceback.print_exc()


def get_response_from_openai(text):
    try:
        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": general_system_prompt},
                {"role": "user", "content": text}
            ],
            max_tokens=60,
            temperature=0.3,
            top_p=0.8
        )
        return completion.choices[0].message.content.strip()
    except Exception as e:
        print("OpenAI çağrı hatası:", e)
        traceback.print_exc()
        return "Üzgünüm, sunucu hatası oluştu."


def listen_from_customer(stop_event: threading.Event):
    r = sr.Recognizer()
    r.pause_threshold = 1.2
    r.energy_threshold = 400
    r.dynamic_energy_threshold = True
    full_text = []

    try:
        with sr.Microphone() as source:
            print("Mikrofon hazır.")
            r.adjust_for_ambient_noise(source, duration=1)
            print("Konuşmaya başladı.")

            while not stop_event.is_set():
                try:
                    audio = r.listen(source, timeout=None, phrase_time_limit=8)
                    try:
                        text = r.recognize_google(audio, language="tr-TR")
                        print("✔️ Algılanan metin:", text)
                        full_text.append(text)
                    except sr.UnknownValueError:
                        print("❌ Ses anlaşılamadı.")
                        continue
                except Exception as e:
                    print("Dinleme hatası:", e)
                    traceback.print_exc()
                    break

    except Exception as e:
        print("Mikrofone açma hatası:", e)
        traceback.print_exc()

    final_text = " ".join(full_text).strip()
    print("Son metin:", final_text)
    return final_text if final_text else None
