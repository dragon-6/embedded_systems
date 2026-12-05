const messageEl = document.querySelector("#message");

function showMessage(text) {
  messageEl.textContent = text;
}

async function refreshStatus() {
  try {
    const response = await fetch("/api/status", { cache: "no-store" });
    if (!response.ok) {                         // HTTP 오류 응답을 구분
      throw new Error(`HTTP ${response.status}`);
    }
    const data = await response.json();         // JSON 본문을 객체로 변환
    document.querySelector("#temperature").textContent =
      data.temperature ?? "--";                 // null은 --로 표시
    document.querySelector("#humidity").textContent =
      data.humidity ?? "--";
    document.querySelector("#sensor-status").textContent =
      data.sensor_status;
    document.querySelector("#updated-at").textContent =
      data.updated_at ?? "--";
    if (messageEl.textContent.startsWith("연결 오류")) {
      showMessage("");                          // 연결이 복구되면 오류 문구 삭제
    }
  } catch (error) {
    showMessage("연결 오류: " + error.message);
  }
}

async function poll() {                         // 이전 조회가 끝난 뒤 다음 조회 예약
  await refreshStatus();
  window.setTimeout(poll, 2000);
}
poll();

async function setLed(state) {
  try {
    const res = await fetch("/api/led", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ state }),
    });
    const data = await res.json();
    showMessage(res.ok ? "LED " + state + " 요청 접수" : (data.error || "요청 실패"));
  } catch (e) {
    showMessage("서버에 연결할 수 없습니다");
  }
  setTimeout(updateLedInfo, 300);
}

async function updateLedInfo() {
  try {
    const res = await fetch("/api/status", { cache: "no-store" });
    const s = await res.json();
    document.querySelector("#led-state").textContent = s.led_state;
    document.querySelector("#mode").textContent = s.mode;
  } catch (e) {}
}

document.querySelectorAll("button[data-state]").forEach((b) => {
  b.addEventListener("click", () => setLed(b.dataset.state));
});
updateLedInfo();
