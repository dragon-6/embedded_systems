from gpiozero import DigitalInputDevice
from datetime import datetime
from signal import pause

def ts():
    return datetime.now().strftime("%H:%M:%S")

radar = DigitalInputDevice(27)
radar.when_activated = lambda: print(ts(), "레이더: 존재 감지 (HIGH)")
radar.when_deactivated = lambda: print(ts(), "레이더: 존재 없음 (LOW)")

print("현재 값:", radar.value)
print("책상에 가만히 앉아 보세요. 종료는 Ctrl+C")
pause()
