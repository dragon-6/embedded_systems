import csv
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from sensor_db import connect

KST = ZoneInfo("Asia/Seoul")

day = sys.argv[1] if len(sys.argv) > 1 else datetime.now(KST).strftime("%Y-%m-%d")
next_day = (datetime.strptime(day, "%Y-%m-%d")
            + timedelta(days=1)).strftime("%Y-%m-%d")
start_ts = f"{day}T00:00:00+09:00"
end_ts = f"{next_day}T00:00:00+09:00"

conn = connect()
rows = conn.execute("""
SELECT timestamp, temperature, humidity
FROM readings
WHERE status = 'OK' AND timestamp >= ? AND timestamp < ?
ORDER BY timestamp ASC
""", (start_ts, end_ts)).fetchall()
stats = conn.execute("""
SELECT AVG(temperature), MIN(temperature), MAX(temperature),
       AVG(humidity), COUNT(*)
FROM readings
WHERE status = 'OK' AND timestamp >= ? AND timestamp < ?
""", (start_ts, end_ts)).fetchone()
errors = conn.execute("""
SELECT COUNT(*) FROM readings
WHERE status = 'ERROR' AND timestamp >= ? AND timestamp < ?
""", (start_ts, end_ts)).fetchone()[0]
conn.close()

avg_t, min_t, max_t, avg_h, count = stats


def build_report(day, avg_t, min_t, max_t, avg_h, count, errors):
    if count == 0:                          # 정상 0건이면 None의 .1f 형식화를 피함
        items = f"<li>정상 기록 없음 · 오류 {errors}건</li>"
    else:
        items = f"""
 <li>평균 온도: {avg_t:.1f} °C</li>
 <li>최저/최고: {min_t:.1f} / {max_t:.1f} °C</li>
 <li>평균 습도: {avg_h:.1f} %</li>
 <li>정상 {count}건 · 오류 {errors}건</li>"""
    return f"""<!doctype html>
<html lang="ko"><meta charset="utf-8">
<title>{day} 센서 리포트</title>
<h1>{day} 센서 리포트</h1>
<ul>{items}
</ul></html>"""


# 1) HTML 리포트 저장
REPORT_DIR = Path("reports")
REPORT_DIR.mkdir(exist_ok=True)
report_path = REPORT_DIR / f"report_{day}.html"
report_path.write_text(
    build_report(day, avg_t, min_t, max_t, avg_h, count, errors),
    encoding="utf-8",
)
print("생성:", report_path.resolve())

# 2) 조회 결과를 CSV로 내보내기
with open("daily_export.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["timestamp", "temperature", "humidity"])
    writer.writerows(rows)

# 3) 행 수 비교
with open("daily_export.csv", newline="", encoding="utf-8") as file:
    exported = sum(1 for _ in csv.reader(file)) - 1     # 헤더 제외
print("DB 정상 건수:", count, "| 내보낸 CSV 행:", exported,
      "| 일치:", count == exported == len(rows))