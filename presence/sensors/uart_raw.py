import serial

ser = serial.Serial("/dev/serial0", 256000, timeout=1)
print("수신 대기 중. 종료는 Ctrl+C")

try:
    while True:
        data = ser.read(64)
        if data:
            print(len(data), "바이트:", data.hex(" "))
        else:
            print("수신 없음")
except KeyboardInterrupt:
    pass
finally:
    ser.close()