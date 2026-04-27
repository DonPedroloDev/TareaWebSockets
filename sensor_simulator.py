import requests
import random
import time
from datetime import datetime

DEVICES = ["SRV-01", "SRV-02", "SRV-03"]

# Cambia este puerto si cambiaste el servidor a 5001
URL = "http://localhost:5001/api/sensor"

print(f"🔌 Simulador iniciado — enviando datos a {URL}")
print("   Presiona Ctrl+C para detener\n")

state = {dev: {"temp": 25.0, "cpu": 30.0, "fan": 1200, "power": 200.0} for dev in DEVICES}

while True:
    for device_id in DEVICES:
        s = state[device_id]

        s["temp"]  = round(max(20, min(45, s["temp"]  + random.uniform(-0.5, 0.8))), 1)
        s["cpu"]   = round(max(5,  min(95, s["cpu"]   + random.uniform(-3,   5))),   1)
        s["fan"]   = int( max(800, min(2000, s["fan"] + random.randint(-50, 80))))
        s["power"] = round(max(100, min(400, s["power"]+ random.uniform(-5, 8))),    1)

        payload = {
            "device_id":    device_id,
            "timestamp":    datetime.now().strftime("%H:%M:%S"),
            "temperature_c": s["temp"],
            "power_w":       s["power"],
            "cpu_percent":   s["cpu"],
            "fan_rpm":       s["fan"],
        }

        try:
            r = requests.post(URL, json=payload, timeout=2)
            print(f"[{payload['timestamp']}] {device_id} → "
                  f"Temp: {s['temp']}°C  CPU: {s['cpu']}%  "
                  f"Fan: {s['fan']}rpm  Power: {s['power']}W  ({r.status_code})")
        except Exception as e:
            print(f"❌ Error enviando datos: {e}")

        time.sleep(0.7)

    time.sleep(1.3)