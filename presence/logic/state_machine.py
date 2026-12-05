import time

ABSENT = "부재"
ENTERING = "진입"
PRESENT = "존재"
LEAVING = "퇴실 확인 중"

ENTER_TIMEOUT = 5     # 진입 후 레이더 확인 대기(초)
LEAVE_CONFIRM = 30    # 퇴실 확인 시간(초)
PIR_WINDOW = 10       # 레이더 HIGH 전 PIR 인정 시간(초)


class PresenceMachine:
    def __init__(self):
        self.state = ABSENT
        self.since = time.time()
        self.events = []        # (시각, 종류)
        self.last_pir = None    # 마지막 PIR 반응 시각
        self.started = False    # 첫 update 여부

    def _go(self, new_state, now):
        self.state = new_state
        self.since = now

    def update(self, pir, radar, now=None):
        """pir, radar: 0 또는 1. 상태가 바뀌면 (이전, 이후)를 반환."""
        now = time.time() if now is None else now
        old = self.state

        if pir:
            self.last_pir = now
        first = not self.started
        self.started = True

        if self.state == ABSENT:
            if radar:
                recent_pir = (self.last_pir is not None
                              and (now - self.last_pir) <= PIR_WINDOW)
                if not first and not recent_pir:
                    self.events.append((now, "의심 이벤트"))
                self._go(PRESENT, now)
            elif pir:
                self._go(ENTERING, now)

        elif self.state == ENTERING:
            if radar:
                self._go(PRESENT, now)
            elif now - self.since >= ENTER_TIMEOUT:
                self.events.append((now, "오탐 후보"))
                self._go(ABSENT, now)

        elif self.state == PRESENT:
            if not radar:
                self._go(LEAVING, now)

        elif self.state == LEAVING:
            if radar:
                self._go(PRESENT, now)
            elif now - self.since >= LEAVE_CONFIRM:
                self._go(ABSENT, now)

        return (old, self.state) if old != self.state else None