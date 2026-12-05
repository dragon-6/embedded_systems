import csv
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import board
import adafruit_dht

KST = ZoneInfo("Asia/Seoul")
CSV_PATH = Path("environment.csv")
DEVICE_ID = "pi01"                  # 장치 식별자 (원하는 이름으로 바꿔도 됨)
HEADER = ["timestamp", "temperature", "humidity",
          "status", "device_id", "error_message"]


def now_text():
    return datetime.now(KST).isoformat(timespec="seconds")


def ensure_header():                # 파일이 없을 때만 헤더 작성
    if not CSV_PATH.exists():
        with CSV_PATH.open("a", newline="", encoding="utf-8") as file:
            csv.writer(file).writerow(HEADER)


def validate(t, h):                 # 값 존재 여부와 허용 범위 검사
    if t is None or h is None:
        raise ValueError("missing value")
    if not (-40.0 <= t <= 80.0):
        raise ValueError("temperature range")
    if not (0.0 <= h <= 100.0):
        raise ValueError("humidity range")
    return round(t, 1), round(h, 1)


def append_csv(record):             # 레코드 한 건을 추가
    with CSV_PATH.open("a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([           # 헤더와 동일한 열 순서
            record["timestamp"],
            record["temperature"],  # None은 빈 칸으로 저장됨
            record["humidity"],
            record["status"],
            record["device_id"],
            record["error_message"],
        ])
        file.flush()


ensure_header()
sensor = adafruit_dht.DHT22(board.D17, use_pulseio=False)

try:
    try:
        t, h = validate(sensor.temperature, sensor.humidity)    # 센서 측정
        status, error = "OK", None                              # 정상 상태
    except (RuntimeError, ValueError) as exc:
        t, h = None, None           # 실패 값을 0으로 저장하지 않음
        status, error = "ERROR", str(exc)   # 원인 보관

    record = {
        "timestamp": now_text(),
        "temperature": t,
        "humidity": h,
        "status": status,
        "device_id": DEVICE_ID,
        "error_message": error,
    }
    append_csv(record)              # 함수 정의만으로는 저장되지 않음, 호출 필요
    print("저장:", record)
finally:
    sensor.exit()                   # 어떤 경우에도 센서 자원 정리