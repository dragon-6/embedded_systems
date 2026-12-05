import csv
from pathlib import Path

from sensor_db import connect, create_table, insert_record

CSV_PATH = Path("environment.csv")


def to_float(text):
    return float(text) if text != "" else None   # 빈 칸은 NULL로 저장


conn = connect()
create_table(conn)

count = conn.execute("SELECT COUNT(*) FROM readings").fetchone()[0]
if count > 0:
    print(f"이미 {count}건이 저장돼 있어 건너뜁니다. 다시 하려면 sensors.db를 지우세요.")
else:
    with CSV_PATH.open("r", newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            insert_record(conn, {
                "timestamp": row["timestamp"],
                "temperature": to_float(row["temperature"]),
                "humidity": to_float(row["humidity"]),
                "status": row["status"],
                "device_id": row["device_id"],
                "error_message": row["error_message"] or None,
            })

total = conn.execute("SELECT COUNT(*) FROM readings").fetchone()[0]
print("DB 저장 행:", total)
for status, n in conn.execute(
    "SELECT status, COUNT(*) FROM readings GROUP BY status"
):
    print(status, n)

conn.close()