import time

ABSENT = "부재"
ENTERING = "진입"
PRESENT = "존재"
LEAVING = "퇴실 확인 중"

ENTER_TIMEOUT = 5
LEAVE_CONFIRM = 30
PIR_WINDOW = 10       # 레이더 HIGH 전 PIR 인정 시간(초)
PIR_AFTER = 5         # 레이더 HIGH 후 PIR 인정 시간(초)


class PresenceMachine:
    def __init__(self):
        self.state = ABSENT
        self.since = time.time()
        self.events = []
        self.last_pir = None
        self.started = False
        self.pending = None   # 의심 여부를 기다리는 입장 시각

    def _go(self, new_state, now):
        self.state = new_state
        self.since = now

    def update(self, pir, radar, now=None):
        now = time.time() if now is None else now
        old = self.state

        if pir:
            self.last_pir = now
        first = not self.started
        self.started = True

        # 입장 후 PIR 확인 대기 처리
        if self.pending is not None:
            if pir:
                self.pending = None
            elif now - self.pending >= PIR_AFTER:
                self.events.append((self.pending, "의심 이벤트"))
                self.pending = None

        if self.state == ABSENT:
            if radar:
                recent = (self.last_pir is not None
                          and (now - self.last_pir) <= PIR_WINDOW)
                if not first and not recent:
                    self.pending = now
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