"""Optional extension: simulated drive that speaks a warning on risky segments."""
import pandas as pd
try:
    import pyttsx3; tts = pyttsx3.init()
except Exception:
    tts = None
res = pd.read_csv("results.csv")
drive_speed = 58  # simulated km/h
for r in res.itertuples():
    if r.band == "High" and drive_speed > r.speed_limit:
        msg = f"{str(r.context).replace('_',' ')} ahead. Limit {r.speed_limit}. Please slow down."
        print("ALERT:", msg)
        if tts: tts.say(msg); tts.runAndWait()
