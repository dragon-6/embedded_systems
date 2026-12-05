import sqlite3, os
from datetime import datetime
from state_machine import PresenceMachine, PRESENT, LEAVING

DB = os.path.join(os.path.dirname(__file__), "..", "data", "presence.db")
PIR_HOLD = 10
DATE = "2026-12-06 "


def to_ts(s):
    return datetime.strptime(DATE + s, "%Y-%m-%d %H:%M:%S").timestamp()


def analyze(scenario, start, end, truth):
    a, b = to_ts(start), to_ts(end)
    conn = sqlite3.connect(DB)
    rows = conn.execute(
        "SELECT ts, pir, radar FROM raw_log WHERE scenario=? ORDER BY id",
        (scenario,)).fetchall()
    conn.close()

    m = PresenceMachine()
    pir_s, radar_s, last_pir = 0, 0, None
    i, n = 0, 0
    said = {"PIR 단독": 0, "레이더 단독": 0, "하이브리드": 0}

    # 로그 시작 시점부터 재생해서 상태 머신이 앞 이력을 갖게 함
    t = rows[0][0] if rows else a
    while t <= b:
        while i < len(rows) and rows[i][0] <= t:
            pir_s, radar_s = rows[i][1], rows[i][2]
            if pir_s:
                last_pir = rows[i][0]
            i += 1
        if pir_s:
            last_pir = t
        m.update(pir_s, radar_s, now=t)
        if t >= a:
            said["PIR 단독"] += int(last_pir is not None and t - last_pir <= PIR_HOLD)
            said["레이더 단독"] += radar_s
            said["하이브리드"] += int(m.state in (PRESENT, LEAVING))
            n += 1
        t += 1

    print(f"[{scenario}] {start}~{end}, 정답={'있음' if truth else '없음'}, {n}초")
    for name, v in said.items():
        if truth:
            print(f"  {name}: 놓침률 {100 * (n - v) / n:.1f}%")
        else:
            print(f"  {name}: 오탐률 {100 * v / n:.1f}%")


if __name__ == "__main__":
    for hold in (5, 10, 30, 60):
        PIR_HOLD = hold
        print(f"--- PIR 유지 {hold}초 ---")
        analyze("독서", "02:17:32", "02:26:25", 1)
        analyze("수면1", "02:51:05", "02:53:44", 1)
        analyze("타이핑1", "03:00:44", "03:07:38", 1)
        analyze("빈방1", "02:34:41", "02:39:46", 0)
        analyze("빈방2", "02:43:23", "02:46:36", 0)