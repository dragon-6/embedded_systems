import sqlite3, os, time
from datetime import datetime
from flask import Flask, jsonify, Response

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "presence.db")
PRESENT = ("존재", "퇴실 확인 중")
app = Flask(__name__)

PAGE = """<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>재실 감지</title>
<style>
:root{--bg:#f5f5f7;--card:#fff;--text:#1d1d1f;--sub:#86868b;--line:#e8e8ed;--shadow:0 2px 12px rgba(0,0,0,.05)}
@media(prefers-color-scheme:dark){:root{--bg:#000;--card:#1c1c1e;--text:#f5f5f7;--sub:#98989d;--line:#2c2c2e;--shadow:none}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);
 font-family:-apple-system,BlinkMacSystemFont,"SF Pro Display","Apple SD Gothic Neo","Pretendard","Noto Sans KR",sans-serif;
 -webkit-font-smoothing:antialiased}
.wrap{max-width:860px;margin:0 auto;padding:40px 20px 60px}
header{display:flex;justify-content:space-between;align-items:center;margin-bottom:24px}
h1{font-size:28px;font-weight:700;letter-spacing:-.02em;margin:0}
.live{font-size:22px;font-weight:600;letter-spacing:-.01em;font-variant-numeric:tabular-nums;display:flex;align-items:center}
.live::before{content:"";display:inline-block;width:9px;height:9px;border-radius:50%;background:#34c759;margin-right:10px;animation:p 2s infinite}
@keyframes p{50%{opacity:.3}}
.card{background:var(--card);border-radius:22px;padding:24px;box-shadow:var(--shadow);margin-bottom:16px}
.hero{text-align:center;padding:40px 24px}
.dot{width:14px;height:14px;border-radius:50%;display:inline-block;margin-right:10px;vertical-align:middle;transition:background .4s}
.state{font-size:44px;font-weight:700;letter-spacing:-.03em}
.since{margin-top:8px;color:var(--sub);font-size:15px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-bottom:16px}
.grid .card{margin:0;padding:18px 20px}
.label{font-size:12px;color:var(--sub);margin-bottom:6px}
.val{font-size:22px;font-weight:600;letter-spacing:-.02em}
h2{font-size:15px;font-weight:600;margin:0 0 10px}
.bar{position:relative;height:12px;border-radius:6px;background:var(--line);overflow:hidden}
.seg{position:absolute;top:0;bottom:0;background:#34c759;border-radius:6px}
.axis{display:flex;justify-content:space-between;font-size:11px;color:var(--sub);margin-top:8px}
.list{max-height:190px;overflow-y:auto;margin-right:-8px;padding-right:8px}
.list::-webkit-scrollbar{width:6px}
.list::-webkit-scrollbar-thumb{background:var(--line);border-radius:3px}
.row{display:flex;justify-content:space-between;gap:12px;padding:7px 0;border-bottom:1px solid var(--line);font-size:13px}
.row:last-child{border:0}
.row span:first-child{color:var(--sub);font-variant-numeric:tabular-nums;white-space:nowrap}
.row span:last-child{text-align:right}
.empty{color:var(--sub);font-size:13px;padding:6px 0}
.pill{font-size:12px;padding:2px 10px;border-radius:10px;background:var(--line);font-weight:500}
.two{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.two .card{margin:0;padding:18px 20px}
@media(max-width:640px){.two{grid-template-columns:1fr}}
</style></head><body><div class="wrap">
<header><h1>재실 감지</h1><div class="live" id="clock">연결 중</div></header>

<div class="card hero">
  <div class="state"><span class="dot" id="dot"></span><span id="state">-</span></div>
  <div class="since" id="since"></div>
</div>

<div class="grid">
  <div class="card"><div class="label">오늘 존재 시간</div><div class="val" id="today">-</div></div>
  <div class="card"><div class="label">PIR</div><div class="val" id="pir">-</div></div>
  <div class="card"><div class="label">레이더</div><div class="val" id="radar">-</div></div>
</div>

<div class="card">
  <h2>오늘의 타임라인</h2>
  <div class="bar" id="bar"></div>
  <div class="axis"><span>00시</span><span>06시</span><span>12시</span><span>18시</span><span>24시</span></div>
</div>

<div class="two">
  <div class="card"><h2>상태 변화</h2><div class="list" id="states"></div></div>
  <div class="card"><h2>이벤트 <span class="pill" id="evcount"></span></h2><div class="list" id="events"></div></div>
</div>
</div>
<script>
const COLORS={"존재":"#34c759","진입":"#ff9f0a","퇴실 확인 중":"#ff9f0a","부재":"#8e8e93"};
function dur(s){s=Math.max(0,Math.floor(s));const h=Math.floor(s/3600),m=Math.floor(s%3600/60);
 return h?`${h}시간 ${m}분`:m?`${m}분 ${s%60}초`:`${s}초`}
let last=null,offset=0;
function fill(id,html){
 const el=document.getElementById(id),top=el.scrollTop;
 if(el.dataset.h!==html){el.innerHTML=html;el.dataset.h=html;el.scrollTop=top}
}
async function load(){
 try{
  const d=await (await fetch('/api/status')).json();
  offset=d.now-Date.now()/1000; last=d;
  const st=d.current||'기록 없음';
  document.getElementById('state').textContent=st;
  document.getElementById('dot').style.background=COLORS[st]||'#8e8e93';
  document.getElementById('today').textContent=dur(d.present_sec);
  document.getElementById('pir').textContent=d.pir===null?'-':(d.pir?'감지':'대기');
  document.getElementById('radar').textContent=d.radar===null?'-':(d.radar?'존재':'없음');
  document.getElementById('bar').innerHTML=d.segments.map(s=>
   `<div class="seg" style="left:${s[0]*100}%;width:${Math.max((s[1]-s[0])*100,.4)}%"></div>`).join('');
  fill('states',d.states.length?d.states.map(r=>
   `<div class="row"><span>${r.time}</span><span>${r.old} → ${r.new}</span></div>`).join(''):'<div class="empty">아직 기록이 없습니다</div>');
  document.getElementById('evcount').textContent=`오늘 ${d.event_total}건`;
  fill('events',d.events.length?d.events.map(r=>
   `<div class="row"><span>${r.time}</span><span>${r.kind}</span></div>`).join(''):'<div class="empty">이벤트가 없습니다</div>');
 }catch(e){document.getElementById('clock').textContent='연결 끊김'}
}
function tick(){
 if(!last)return;
 const now=Date.now()/1000+offset;
 document.getElementById('since').textContent=last.since?`${dur(now-last.since)} 전부터`:'';
 document.getElementById('clock').textContent=new Date().toLocaleTimeString('ko-KR');
}
load();setInterval(load,2000);setInterval(tick,1000);
</script></body></html>"""


def fmt(ts):
    return datetime.fromtimestamp(ts).strftime("%m-%d %H:%M:%S")


@app.route("/")
def index():
    return Response(PAGE, mimetype="text/html")


@app.route("/api/status")
def status():
    now = time.time()
    midnight = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    conn = sqlite3.connect(DB_PATH)

    last = conn.execute("SELECT ts, new_state FROM state_log ORDER BY id DESC LIMIT 1").fetchone()
    prev = conn.execute("SELECT new_state FROM state_log WHERE ts<? ORDER BY id DESC LIMIT 1",
                        (midnight,)).fetchone()
    rows = conn.execute("SELECT ts, new_state FROM state_log WHERE ts>=? ORDER BY id",
                        (midnight,)).fetchall()

    segs, cur_state, cur_t = [], (prev[0] if prev else None), midnight
    for ts, st in rows:
        if cur_state in PRESENT:
            segs.append((cur_t, ts))
        cur_state, cur_t = st, ts
    if cur_state in PRESENT:
        segs.append((cur_t, now))
    present_sec = sum(e - s for s, e in segs)

    raw = conn.execute("SELECT pir, radar FROM raw_log ORDER BY id DESC LIMIT 1").fetchone()
    states = conn.execute(
        "SELECT ts, old_state, new_state FROM state_log ORDER BY id DESC LIMIT 100").fetchall()
    events = conn.execute(
        "SELECT ts, kind FROM event_log ORDER BY id DESC LIMIT 100").fetchall()
    event_total = conn.execute("SELECT COUNT(*) FROM event_log WHERE ts>=?", (midnight,)).fetchone()[0]
    conn.close()

    return jsonify(
        now=now,
        current=last[1] if last else None,
        since=last[0] if last else None,
        present_sec=present_sec,
        segments=[[(s - midnight) / 86400, (e - midnight) / 86400] for s, e in segs],
        pir=raw[0] if raw else None,
        radar=raw[1] if raw else None,
        states=[dict(time=fmt(t), old=o or "-", new=n) for t, o, n in states],
        events=[dict(time=fmt(t), kind=k) for t, k in events],
        event_total=event_total,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)