import sqlite3, os, sys
from datetime import datetime

DB = os.path.join(os.path.dirname(__file__), "..", "data", "presence.db")
PIR_HOLD = 60   # PIR 단독: 마지막 반응 후 있음으로 보는 시간(초)


def to_ts(s):
    return datetime.strptime("2026-12-06 " + s, "%Y-%m-%d %H:%M:%S").timestamp()


def analyze(scenario, start, end, truth):
    """truth: 1이면 구간 내내 사람 있음, 0이면 없음."""
    a, b = to_ts(start), to_ts(end)
    conn = sqlite3.connect(DB)
    rows = conn.execute(
        "SELECT ts, pir, radar FROM raw_log WHERE scenario=? ORDER BY id",
        (scenario,)).fetchall()
    conn.close()

    # 1초 간격으로 재생
    pir_state, radar_state, last_pir = 0, 0, None
    i = 0
    total = {"PIR 단독": 0, "레이더 단독": 0}
    n = 0
    t = a
    while t <= b:
        while i < len(rows) and rows[i][0] <= t:
            pir_state, radar_state = rows[i][1], rows[i][2]
            if pir_state:
                last_pir = rows[i][0]
            i += 1
        if pir_state:
            last_pir = t
        pir_say = int(last_pir is not None and t - last_pir <= PIR_HOLD)
        total["PIR 단독"] += pir_say
        total["레이더 단독"] += radar_state
        n += 1
        t += 1

    print(f"[{scenario}] {start}~{end}, 정답={'있음' if truth else '없음'}, {n}초")
    for name, said in total.items():
        if truth:
            print(f"  {name}: 놓침률 {100 * (n - said) / n:.1f}%")
        else:
            print(f"  {name}: 오탐률 {100 * said / n:.1f}%")


if __name__ == "__main__":
    for hold in (5, 10, 30, 60):
        PIR_HOLD = hold
        print(f"--- PIR 유지 {hold}초 ---")
        analyze("타이핑1", "03:00:44", "03:07:38", 1)