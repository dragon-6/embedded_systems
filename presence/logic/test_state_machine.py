from state_machine import PresenceMachine

m = PresenceMachine()
t = 1000.0

def step(pir, radar, dt, label):
    global t
    t += dt
    ch = m.update(pir, radar, now=t)
    print(f"{label:28} -> {m.state}", ch or "")

step(0, 0, 1, "시작")
step(1, 0, 1, "PIR 반응")
step(0, 1, 1, "레이더 HIGH")
step(0, 1, 60, "가만히 1분")
step(0, 0, 1, "레이더 LOW")
step(0, 0, 31, "30초 이상 LOW")
step(1, 0, 1, "PIR만 반응")
step(0, 0, 6, "5초 지나도 레이더 없음")
print("이벤트:", m.events)