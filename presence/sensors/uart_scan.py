import serial
import time

PORT = "/dev/serial0"
BAUDS = [256000, 115200, 9600, 19200, 38400, 57600, 230400, 460800]

for baud in BAUDS:
    s = serial.Serial(PORT, baud, timeout=0.5)
    s.reset_input_buffer()
    t = time.time()
    data = b""
    while time.time() - t < 2:
        data += s.read(64)
    s.close()
    print(f"{baud:>7} 바이트 {len(data):>4} / 앞부분: {data[:12].hex(' ')}")