from gpiozero import MotionSensor, DigitalInputDevice
from datetime import datetime
import csv, os, threading

os.makedirs("presence/data", exist_ok=True)
path = "presence/data/log_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".csv"
f = open(path, "w", newline="", buffering=1)
w = csv.writer(f)
w.writerow(["time", "source", "value"])
lock = threading.Lock()

def log(source, value):
    t = datetime.now().strftime("%H:%M:%S.%f")[:-3]
    with lock:
        w.writerow([t, source, value])
        print(t, source, value)

pir = MotionSensor(4)
radar = DigitalInputDevice(27)

pir.when_motion = lambda: log("pir", 1)
pir.when_no_motion = lambda: log("pir", 0)
radar.when_activated = lambda: log("radar", 1)
radar.when_deactivated = lambda: log("radar", 0)

log("pir", int(pir.motion_detected))
log("radar", radar.value)
print("기록 시작. 입력(엔터): s=앉음, l=자리 뜸, q=종료")

try:
    while True:
        cmd = input().strip().lower()
        if cmd == "q":
            break
        elif cmd == "s":
            log("mark", "sit")
        elif cmd == "l":
            log("mark", "leave")
except KeyboardInterrupt:
    pass
finally:
    f.close()
    print("저장:", path)
    