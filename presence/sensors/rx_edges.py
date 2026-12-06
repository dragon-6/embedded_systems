from gpiozero import DigitalInputDevice
import time

pin = DigitalInputDevice(15, pull_up=False)
n = 0

def cb():
    global n
    n += 1

pin.when_activated = cb
pin.when_deactivated = cb
time.sleep(3)
print("변화 횟수:", n, "/ 마지막 레벨:", pin.value)