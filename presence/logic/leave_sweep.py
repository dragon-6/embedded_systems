"""퇴실 확인 시간(LEAVE_CONFIRM)을 바꿔 가며 저장된 raw_log를 재생하는 스크립트.
DB와 state_machine.py는 수정하지 않는다. 실행: python presence/logic/leave_sweep.py
"""
import os
import sys
import sqlite3
import statistics
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import state_machine as sm

DB = os.path.join(HERE, "..", "data", "presence.db")
DAY = "2026-12-06 "
PRESENT = ("존재", "퇴실 확인 중")
LEAVES = [10, 15, 20, 30, 45, 60]

# (시나리오, 사람이 있던 구간 시작, 끝)
PRESENT_CASES = [
    ("수면1", "02:51:05", "02:53:44"),
    ("수면2", "22:33:32", "22:38:25"),
    ("독서", "02:17:32", "02:26:25"),
    ("타이핑1", "03:00:44", "03:07:38"),
]
# 사람이 없던 구간
EMPTY_CASES = [
    ("빈방1", "02:34:41", "02:39:46"),
    ("빈방2", "02:43:23", "02:46:36"),
]
EXIT_CASES = ["입퇴실1", "입퇴실2"]


def T(s):
    return datetime.strptime(DAY + s, "%Y-%m-%d %H:%M:%S").timestamp()


def load(conn, scenario):
    return conn.execute(
        "SELECT ts, pir, radar FROM raw_log WHERE scenario=? ORDER BY ts", (scenario,)
    ).fetchall()


def replay(rows, t_end, leave):
    """1초 간격으로 상태 머신을 돌려 (t, 상태, pir, radar) 목록을 돌려준다."""
    sm.LEAVE_CONFIRM = leave
    if hasattr(sm.PresenceMachine, "LEAVE_CONFIRM"):
        sm.PresenceMachine.LEAVE_CONFIRM = leave
    m = sm.PresenceMachine()
    state, pir, radar, i = "부재", 0, 0, 0
    out = []
    t = int(rows[0][0]) + 1
    while t <= t_end:
        while i < len(rows) and rows[i][0] <= t:
            pir, radar = rows[i][1], rows[i][2]
            i += 1
        r = m.update(pir, radar, t)
        if r:
            state = r[1]
        out.append((t, state, pir, radar))
        t += 1
    return out


def present_case(conn, name, a, b, leave):
    rows = load(conn, name)
    out = replay(rows, T(b), leave)
    seq = [s for t, s, _, _ in out if T(a) <= t <= T(b)]
    miss = sum(1 for s in seq if s not in PRESENT) / len(seq) * 100
    drops = sum(1 for k in range(1, len(seq)) if seq[k] == "부재" and seq[k - 1] != "부재")
    return miss, drops


def empty_case(conn, name, a, b, leave):
    rows = load(conn, name)
    out = replay(rows, T(b), leave)
    seq = [s for t, s, _, _ in out if T(a) <= t <= T(b)]
    return sum(1 for s in seq if s in PRESENT) / len(seq) * 100


def exit_delays(conn, leave):
    """레이더가 LOW가 된 시각부터 부재로 확정될 때까지의 초."""
    delays = []
    for name in EXIT_CASES:
        rows = load(conn, name)
        out = replay(rows, rows[-1][0], leave)
        for k in range(1, len(out)):
            if out[k - 1][3] == 1 and out[k][3] == 0:
                t0 = out[k][0]
                for j in range(k, len(out)):
                    if out[j][3] == 1:
                        break  # 다시 켜졌으면 퇴실이 아니다
                    if out[j][1] == "부재":
                        delays.append(out[j][0] - t0)
                        break
    return delays


def main():
    conn = sqlite3.connect(DB)
    print("[1] 정지 상태: 놓침률(%) / 잘못 부재로 간 횟수")
    print("퇴실확인  " + "  ".join(f"{n:>12}" for n, _, _ in PRESENT_CASES))
    for L in LEAVES:
        cells = []
        for n, a, b in PRESENT_CASES:
            miss, drops = present_case(conn, n, a, b, L)
            cells.append(f"{miss:5.1f}% /{drops:>2}회")
        print(f"{L:>5}초   " + "  ".join(f"{c:>12}" for c in cells))

    print("\n[2] 빈 방: 오탐률(%)")
    print("퇴실확인  " + "  ".join(f"{n:>8}" for n, _, _ in EMPTY_CASES))
    for L in LEAVES:
        cells = [f"{empty_case(conn, n, a, b, L):5.1f}%" for n, a, b in EMPTY_CASES]
        print(f"{L:>5}초   " + "  ".join(f"{c:>8}" for c in cells))

    print("\n[3] 퇴실: 레이더 LOW 이후 부재 확정까지(초)")
    delay_sig = []
    for L in LEAVES:
        d = exit_delays(conn, L)
        delay_sig.append(tuple(d))
        if d:
            print(f"{L:>5}초   건수 {len(d)}  최소 {min(d)}  중앙값 {statistics.median(d):.0f}  최대 {max(d)}")
        else:
            print(f"{L:>5}초   퇴실 구간 없음")
    conn.close()

    if len(set(delay_sig)) == 1:
        print("\n[주의] 퇴실 확정 시간이 LEAVE_CONFIRM과 무관하게 같습니다. "
              "state_machine.py에서 이 값을 어떻게 쓰는지 확인해야 합니다.")


if __name__ == "__main__":
    main()