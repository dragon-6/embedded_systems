
import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from sensor_db import connect

KST = ZoneInfo("Asia/Seoul")

if len(sys.argv) > 1:
    day = sys.argv[1]                       # 예: 2026-12-05
else:
    day = datetime.now(KST).strftime("%Y-%m-%d")    # 기본은 오늘

next_day = (datetime.strptime(day, "%Y-%m-%d")
            + timedelta(days=1)).strftime("%Y-%m-%d")
start_ts = f"{day}T00:00:00+09:00"          # 시작 포함
end_ts = f"{next_day}T00:00:00+09:00"       # 끝 제외

conn = connect()

# 1) 최신 기록 한 건 (오류 행도 포함)
row = conn.execute("""
SELECT timestamp, temperature, humidity, status
FROM readings
ORDER BY timestamp DESC
LIMIT 1
""").fetchone()
if row is not None:
    print("최신:", *row)

# 2) 기간 조회: 정상 데이터만
rows = conn.execute("""
SELECT timestamp, temperature, humidity
FROM readings
WHERE status = 'OK'
  AND timestamp >= ?
  AND timestamp < ?
ORDER BY timestamp ASC
""", (start_ts, end_ts)).fetchall()
print(f"{day} 정상 기록: {len(rows)}건")
for r in rows[:3]:                          # 처음 3건만 표시
    print(r)

# 3) 통계: 정상 행 기준 + 오류 건수
stats = conn.execute("""
SELECT AVG(temperature), MIN(temperature), MAX(temperature),
       AVG(humidity), COUNT(*)
FROM readings
WHERE status = 'OK'
  AND timestamp >= ?
  AND timestamp < ?
""", (start_ts, end_ts)).fetchone()
errors = conn.execute("""
SELECT COUNT(*) FROM readings
WHERE status = 'ERROR'
  AND timestamp >= ?
  AND timestamp < ?
""", (start_ts, end_ts)).fetchone()[0]

avg_t, min_t, max_t, avg_h, count = stats
if count == 0:                              # 빈 구간이면 None 형식화를 피함
    print("정상 기록이 없습니다.")
else:
    print(f"평균 온도 {avg_t:.1f} ℃ | 최저 {min_t:.1f} ℃ | 최고 {max_t:.1f} ℃")
    print(f"평균 습도 {avg_h:.1f} %RH")
print(f"정상 {count}건 · 오류 {errors}건")

conn.close()