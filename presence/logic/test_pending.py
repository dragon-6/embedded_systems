from state_machine import PresenceMachine

# 1) 레이더가 먼저, PIR이 1초 뒤 -> 의심 이벤트 없어야 함
m = PresenceMachine()
m.update(0, 0, now=1000)
m.update(0, 1, now=1100)
m.update(1, 1, now=1101)
m.update(0, 1, now=1110)
print("정상 입장:", m.events)

# 2) 레이더만 올라오고 PIR 없음 -> 5초 뒤 의심 이벤트 1건
m = PresenceMachine()
m.update(0, 0, now=1000)
m.update(0, 1, now=1100)
m.update(0, 1, now=1106)
print("PIR 없는 입장:", m.events)