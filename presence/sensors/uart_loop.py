import serial

for baud in (9600, 115200, 256000):
    ser = serial.Serial("/dev/serial0", baud, timeout=1)
    ser.reset_input_buffer()
    ser.write(b"hello")
    print(baud, ser.read(5))
    ser.close()