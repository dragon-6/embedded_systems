from gpiozero import DigitalOutputDevice, DigitalInputDevice
import time

out = DigitalOutputDevice(14)
inp = DigitalInputDevice(15, pull_up=False)

for v in (1, 0, 1, 0):
    out.value = v
    time.sleep(0.1)
    print("보냄", v, "받음", inp.value)