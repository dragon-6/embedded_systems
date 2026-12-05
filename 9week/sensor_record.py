import time
import csv
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

KST = ZoneInfo("Asia/Seoul")
CSV_PATH = Path("environment.csv")
DEVICE_ID = "pi01"
HEADER = ["timestamp", "temperature", "humidity",
          "status", "device_id", "error_message"]


def now_text():
    return datetime.now(KST).isoformat(timespec="seconds")


def ensure_header():
    if not CSV_PATH.exists():
        with CSV_PATH.open("a", newline="", encoding="utf-8") as file:
            csv.writer(file).writerow(HEADER)


def validate(t, h):
    if t is None or h is None:
        raise ValueError("missing value")
    if not (-40.0 <= t <= 80.0):
        raise ValueError("temperature range")
    if not (0.0 <= h <= 100.0):
        raise ValueError("humidity range")
    return round(t, 1), round(h, 1)


def read_record(sensor, retries=3):     # 실패하면 최대 3번까지 다시 읽음
    last_error = None
    for attempt in range(retries):
        try:
            t, h = validate(sensor.temperature, sensor.humidity)
            return {
                "timestamp": now_text(),
                "temperature": t,
                "humidity": h,
                "status": "OK",
                "device_id": DEVICE_ID,
                "error_message": None,
            }
        except (RuntimeError, ValueError) as exc:
            last_error = str(exc)
            if attempt < retries - 1:
                time.sleep(2.0)         # DHT22는 최소 2초 간격이 필요함
    return {                            # 모두 실패한 경우만 ERROR 기록
        "timestamp": now_text(),
        "temperature": None,
        "humidity": None,
        "status": "ERROR",
        "device_id": DEVICE_ID,
        "error_message": last_error,
    }


def append_csv(record):
    with CSV_PATH.open("a", newline="", encoding="utf-8") as file:
        csv.writer(file).writerow([
            record["timestamp"], record["temperature"],
            record["humidity"], record["status"],
            record["device_id"], record["error_message"],
        ])
        file.flush()