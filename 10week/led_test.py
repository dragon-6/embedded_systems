from time import sleep
from gpiozero import LED

led = LED(27)               # BCM GPIO27, 물리 13번 핀

try:
    led.on()                # HIGH, 점등
    sleep(2)
finally:
    led.off()               # LOW, 소등
    led.close()             # 사용한 GPIO 자원 반환