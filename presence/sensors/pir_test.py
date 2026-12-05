from gpiozero import MotionSensor
from datetime import datetime
from signal import pause
import time

def ts():
    return datetime.now().strftime("%H:%M:%S")

print("PIR 안정화 대기 중 (60초). 이 동안은 센서 앞에서 움직이지 마세요.")
time.sleep(60)

pir = MotionSensor(4)
pir.when_motion = lambda: print(ts(), "PIR: 움직임 감지")
pir.when_no_motion = lambda: print(ts(), "PIR: 움직임 없음")

print("준비 완료. 센서 앞에서 손을 흔들어 보세요. 종료는 Ctrl+C")
pause()
