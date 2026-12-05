import time

import board
import adafruit_dht

from sensor_record import ensure_header, read_record, append_csv

COUNT = 30          # 저장할 레코드 수
INTERVAL = 5        # 측정 간격(초)

ensure_header()
sensor = adafruit_dht.DHT22(board.D17, use_pulseio=False)
ok = err = 0

try:
    for i in range(1, COUNT + 1):
        record = read_record(sensor)
        append_csv(record)
        if record["status"] == "OK":
            ok += 1
        else:
            err += 1
        print(f"[{i:02d}] {record['timestamp']} | {record['status']} | "
              f"{record['temperature']} | {record['humidity']} | "
              f"{record['error_message']}")
        if i < COUNT:
            time.sleep(INTERVAL)
finally:
    sensor.exit()

print(f"완료: 정상 {ok}건, 오류 {err}건")