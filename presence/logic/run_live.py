import sys, os, time
sys.path.insert(0, os.path.dirname(__file__))

from gpiozero import MotionSensor, DigitalInputDevice
from state_machine import PresenceMachine
import db

db.init_db()
pir = MotionSensor(4)
radar = DigitalInputDevice(27)
m = PresenceMachine()

print("실행 중. 종료는 Ctrl+C")
last_events = 0
try:
    while True:
        ch = m.update(int(pir.motion_detected), radar.value)
        if ch:
            print(time.strftime("%H:%M:%S"), ch[0], "->", ch[1])
            db.log_state(ch[0], ch[1])
        while last_events < len(m.events):
            t, kind = m.events[last_events]
            print(time.strftime("%H:%M:%S", time.localtime(t)), "이벤트:", kind)
            db.log_event(kind, t)
            last_events += 1
        time.sleep(0.1)
except KeyboardInterrupt:
    pass