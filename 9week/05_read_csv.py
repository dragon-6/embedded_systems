import csv
from pathlib import Path

CSV_PATH = Path("environment.csv")

with CSV_PATH.open("r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)       # 헤더를 키로 사용
    rows = list(reader)                 # 모든 행을 리스트로 읽음

print("전체 행:", len(rows))

for row in rows:
    if row["status"] != "OK":
        print("오류 행:", row["timestamp"], row["error_message"])
        continue                        # 오류 행은 숫자 계산에서 제외
    temperature = float(row["temperature"])     # 문자열을 숫자로 변환
    humidity = float(row["humidity"])
    print(row["timestamp"], temperature, humidity)

timestamps = [row["timestamp"] for row in rows]
print("시간순 정렬됨:", timestamps == sorted(timestamps))