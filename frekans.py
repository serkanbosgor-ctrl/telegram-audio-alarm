import sounddevice as sd
import numpy as np
import requests
import time
from collections import deque

# ======================
# TELEGRAM
# ======================
TOKEN = "8795175407:AAH34Tl93GRiEWMSxNP1-bCpVcOGtOAxc-A"
CHAT_ID = "1646854383"

def send(msg):
    try:
        url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
        requests.post(url, data={"chat_id": CHAT_ID, "text": msg})
        print("📱", msg)
    except Exception as e:
        print("TELEGRAM HATA:", e)

# ======================
# SES AYARI
# ======================
fs = 44100
duration = 1

print("🧠 FINAL AI SECURITY v1 START")

send("🧠 AI SECURITY ACTIVE")

# ======================
# REFERANS ÖĞRENME
# ======================
ref_data = []

for i in range(40):
    audio = sd.rec(int(duration * fs), samplerate=fs, channels=1)
    sd.wait()
    energy = np.sqrt(np.mean(audio ** 2))
    ref_data.append(energy)

ref = np.mean(ref_data)
noise = max(np.std(ref_data), ref * 0.15)

print("✔ REF:", ref)

# ======================
# AI MEMORY
# ======================
buffer = deque(maxlen=20)

event_score = 0
stable_hits = 0
last_send = 0
last_change = time.time()

# ======================
# MAIN LOOP
# ======================
while True:
    audio = sd.rec(int(duration * fs), samplerate=fs, channels=1)
    sd.wait()

    energy = np.sqrt(np.mean(audio ** 2))
    buffer.append(energy)

    smooth = np.mean(buffer)

    # ======================
    # ADAPTIVE THRESHOLD
    # ======================
    low = ref * 1.10
    high = ref * 1.60

    print("Enerji:", round(smooth, 6), "SCORE:", event_score)

    # ======================
    # CLASSIFICATION
    # ======================
    if smooth < low:
        state = "STABLE"
        event_score = max(0, event_score - 1)
        stable_hits += 1

    elif smooth < high:
        state = "MOVEMENT"
        event_score += 1
        stable_hits = 0
        last_change = time.time()

    else:
        state = "ANOMALY"
        event_score += 2
        stable_hits = 0
        last_change = time.time()

    print("📊", state)

    # ======================
    # AI STABILITY FILTER
    # ======================
    if stable_hits > 15:
        event_score = max(0, event_score - 2)

    # ======================
    # REAL INTELLIGENT ALARM
    # ======================
    if event_score >= 6:
        if time.time() - last_send > 15:
            send("🚨 AI SECURITY ALERT: Sürekli anormal ses değişimi algılandı!")
            last_send = time.time()

        print("🚨 AI ALARM ACTIVE")
        event_score = 6

    time.sleep(0.2)