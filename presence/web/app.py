import sqlite3, os
from datetime import datetime
from flask import Flask, jsonify, render_template_string

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "presence.db")
app = Flask(__name__)

PAGE = """
<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>재실 감지</title>
<style>
 body{font-family:sans-serif;max-width:640px;margin:2rem auto;padding:0 1rem}
 #state{font-size:2.5rem;font-weight:bold;padding:1rem;border-radius:12px;background:#eee;text-align:center}
 table{width:100%;border-collapse:collapse;margin-top:1rem}
 td,th{border-bottom:1px solid #ddd;padding:6px;text-align:left}
</style></head><body>
<h1>재실 감지</h1>
<div id="state">-</div>
<h3>최근 상태 변화</h3><table id="states"></table>
<h3>이벤트</h3><table id="events"></table>
<script>
async function load(){
  const d = await (await fetch('/api/status')).json();
  document.getElementById('state').textContent = d.current || '기록 없음';
  document.getElementById('states').innerHTML =
    d.states.map(r=>`<tr><td>${r.time}</td><td>${r.old} → ${r.new}</td></tr>`).join('');
  document.getElementById('events').innerHTML =
    d.events.map(r=>`<tr><td>${r.time}</td><td>${r.kind}</td></tr>`).join('');
}
load(); setInterval(load, 2000);
</script></body></html>
"""


def fmt(ts):
    return datetime.fromtimestamp(ts).strftime("%m-%d %H:%M:%S")


@app.route("/")
def index():
    return render_template_string(PAGE)


@app.route("/api/status")
def status():
    conn = sqlite3.connect(DB_PATH)
    states = conn.execute(
        "SELECT ts, old_state, new_state FROM state_log ORDER BY id DESC LIMIT 10").fetchall()
    events = conn.execute(
        "SELECT ts, kind FROM event_log ORDER BY id DESC LIMIT 10").fetchall()
    conn.close()
    return jsonify(
        current=states[0][2] if states else None,
        states=[dict(time=fmt(t), old=o, new=n) for t, o, n in states],
        events=[dict(time=fmt(t), kind=k) for t, k in events],
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)