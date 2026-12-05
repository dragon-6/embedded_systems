import logging
import time
from datetime import datetime
from zoneinfo import ZoneInfo

import adafruit_dht
import board

import queue
import sqlite3
from pathlib import Path
from threading import Lock, Thread

from flask import Flask, jsonify, render_template, request
from gpiozero import LED

app = Flask(__name__)
DB_PATH = Path(__file__).with_name("sensors.db")
LED_PIN = 27

state_lock = Lock()
system_state = {
    "temperature": None,
    "humidity": None,
    "sensor_status": "INIT",
    "led_state": "off",
    "mode": "MANUAL",
    "updated_at": None,
}

command_queue = queue.Queue(maxsize=10)
ALLOWED_LED = {"on", "off"}
ALLOWED_MODE = {"AUTO", "MANUAL"}
TEMP_ON = 25.5       # 이 온도 이상이면 AUTO에서 LED 켬
TEMP_OFF = 25.2     # 이 온도 이하로 내려가면 끔 (경계에서 깜빡이지 않게 1도 여유)
SENSOR_INTERVAL = 5  # 측정 주기(초)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


def seed_state_from_db():
    # 임시: DB의 가장 최근 정상(OK) 측정값으로 초기 상태를 채움
    conn = sqlite3.connect(DB_PATH)
    try:
        row = conn.execute(
            "SELECT timestamp, temperature, humidity, status FROM readings "
            "WHERE status = 'OK' ORDER BY timestamp DESC LIMIT 1"
        ).fetchone()
    finally:
        conn.close()
    if row:
        with state_lock:
            system_state["updated_at"] = row[0]
            system_state["temperature"] = row[1]
            system_state["humidity"] = row[2]
            system_state["sensor_status"] = row[3]


def device_worker():
    # LED는 이 스레드만 만진다
    led = LED(LED_PIN)
    while True:
        cmd = command_queue.get()
        try:
            if cmd == "on":
                led.on()
            else:
                led.off()
            with state_lock:
                system_state["led_state"] = cmd
        finally:
            command_queue.task_done()

def sensor_worker():
    # DHT22는 이 스레드만 읽는다 (GPIO17)
    dht = adafruit_dht.DHT22(board.D17, use_pulseio=False)
    while True:
        status, t, h = "ERROR", None, None
        for _ in range(3):
            try:
                t, h = dht.temperature, dht.humidity
                if t is not None and h is not None and -40 <= t <= 80 and 0 <= h <= 100:
                    status = "OK"
                    break
            except RuntimeError:
                pass
            time.sleep(2)

        now = datetime.now(ZoneInfo("Asia/Seoul")).isoformat(timespec="seconds")
        with state_lock:
            system_state["updated_at"] = now
            system_state["sensor_status"] = status
            if status == "OK":
                system_state["temperature"] = t
                system_state["humidity"] = h
            mode = system_state["mode"]
            led = system_state["led_state"]

        if status == "OK" and mode == "AUTO":
            want = None
            if t >= TEMP_ON and led != "on":
                want = "on"
            elif t <= TEMP_OFF and led != "off":
                want = "off"
            if want:
                try:
                    command_queue.put_nowait(want)
                except queue.Full:
                    app.logger.warning("AUTO 명령 대기열이 가득 참")
        else:
            if status == "ERROR":
                app.logger.warning("센서 읽기 실패, 이전 값 유지")

        time.sleep(SENSOR_INTERVAL)            

@app.after_request
def log_request(resp):
    if request.path != "/api/status" and not request.path.startswith("/static"):
        app.logger.info("%s %s -> %s", request.method, request.path, resp.status_code)
    return resp

@app.get("/")
def index():
    return render_template("index.html")


@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "embedded-web"}), 200


@app.get("/api/status")
def api_status():
    with state_lock:
        return jsonify(dict(system_state)), 200


@app.get("/api/readings")
def api_readings():
    limit = max(1, min(request.args.get("limit", 20, type=int), 100))
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            "SELECT * FROM readings ORDER BY timestamp DESC LIMIT ?", (limit,)
        ).fetchall()
    finally:
        conn.close()
    return jsonify([dict(r) for r in rows]), 200


@app.post("/api/led")
def api_led():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "JSON 본문이 필요합니다"}), 400
    state = data.get("state")
    if state not in ALLOWED_LED:
        return jsonify({"error": "state는 on 또는 off여야 합니다"}), 400
    with state_lock:
        mode = system_state["mode"]
    if mode != "MANUAL":
        return jsonify({"error": "MANUAL 모드에서만 LED를 제어할 수 있습니다"}), 409
    try:
        command_queue.put_nowait(state)
    except queue.Full:
        return jsonify({"error": "명령 대기열이 가득 찼습니다"}), 503
    return jsonify({"accepted": True, "requested": state}), 202


@app.post("/api/mode")
def api_mode():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "JSON 본문이 필요합니다"}), 400
    mode = data.get("mode")
    if mode not in ALLOWED_MODE:
        return jsonify({"error": "mode는 AUTO 또는 MANUAL이어야 합니다"}), 400
    with state_lock:
        system_state["mode"] = mode
    return jsonify({"mode": mode}), 200

if __name__ == "__main__":
    seed_state_from_db()
    Thread(target=device_worker, daemon=True).start()
    Thread(target=sensor_worker, daemon=True).start()
    app.run(host="0.0.0.0", port=5000, debug=False)    