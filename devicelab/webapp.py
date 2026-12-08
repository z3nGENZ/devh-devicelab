"""DEVH DeviceLab web dashboard.

A premium, minimal real-time dashboard backed by the actual toolkit
modules. Live updates use Server-Sent Events (with polling fallback) so
device state streams to the browser as it changes on the machine.

Run:  devicelab-web --host 0.0.0.0 --port 8080
Stdlib only (http.server); no extra dependencies.
"""
from __future__ import annotations

import argparse
import base64
import hmac
import json
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from .core import device_manager
from .core.scoring import health_score
from .modules import adb as adb_mod
from .modules import battery as battery_mod
from .modules import hardware as hardware_mod
from .modules import logcat as logcat_mod
from .modules import partitions as partitions_mod
from .modules import performance as performance_mod
from .modules import security as security_mod
from .modules import storage as storage_mod
from .reports import collect as collect_report
from .reports import html_report

PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>DEVH DeviceLab — Live Dashboard</title>
<style>
:root{--bg:#f7f7f8;--card:#ffffff;--line:#e8e8ec;--text:#111114;--mut:#6b6f7a;--acc:#4f46e5;--ok:#0a9d58;--warn:#d97706;--bad:#dc2626;--radius:18px}
*{box-sizing:border-box}html{-webkit-font-smoothing:antialiased}
body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,sans-serif;background:var(--bg);color:var(--text)}
a{color:var(--acc);text-decoration:none}
header{position:sticky;top:0;z-index:5;background:rgba(247,247,248,.85);backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.hwrap{max-width:1180px;margin:0 auto;padding:.9rem 1.4rem;display:flex;align-items:center;justify-content:space-between;gap:1rem}
.brand{display:flex;align-items:center;gap:.7rem}.mark{width:34px;height:34px;border-radius:10px;background:#111114;color:#fff;display:grid;place-items:center;font-weight:700;font-size:.8rem;letter-spacing:.02em}
.brand h1{margin:0;font-size:1.05rem;font-weight:650;letter-spacing:-.01em}.brand .sub{color:var(--mut);font-size:.78rem}
.live{display:flex;align-items:center;gap:.5rem;font-size:.8rem;color:var(--mut);border:1px solid var(--line);background:var(--card);padding:.38rem .8rem;border-radius:999px}
.dot{width:8px;height:8px;border-radius:50%;background:var(--ok);box-shadow:0 0 0 0 rgba(10,157,88,.5);animation:pulse 1.8s infinite}
@keyframes pulse{70%{box-shadow:0 0 0 7px rgba(10,157,88,0)}100%{box-shadow:0 0 0 0 rgba(10,157,88,0)}}
main{max-width:1180px;margin:0 auto;padding:1.4rem;display:grid;gap:1rem}
.pills{display:flex;gap:.5rem;flex-wrap:wrap}
.pill{border:1px solid var(--line);background:var(--card);border-radius:999px;padding:.45rem 1rem;font-size:.85rem;cursor:pointer;color:var(--mut)}
.pill.on{border-color:#111114;color:var(--text);font-weight:600}
.hero{display:grid;gap:1rem}@media(min-width:900px){.hero{grid-template-columns:300px 1fr}}
.card{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:1.25rem 1.35rem}
.card h2{margin:0 0 .9rem;font-size:.82rem;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--mut)}
.scorewrap{display:flex;align-items:center;gap:1.2rem}
.ring{position:relative;width:118px;height:118px;flex:none}
.ring svg{transform:rotate(-90deg)}
.ring .num{position:absolute;inset:0;display:grid;place-items:center;text-align:center}
.ring .num b{font-size:1.9rem;font-weight:700;letter-spacing:-.02em;line-height:1}
.ring .num span{font-size:.68rem;color:var(--mut);letter-spacing:.06em}
.comp{font-size:.83rem;color:var(--mut);display:grid;gap:.32rem}
.comp b{color:var(--text);font-weight:600}
.stats{display:grid;grid-template-columns:repeat(2,1fr);gap:1rem}@media(min-width:700px){.stats{grid-template-columns:repeat(4,1fr)}}
.stat{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:1.1rem 1.2rem}
.stat .k{font-size:.75rem;color:var(--mut);letter-spacing:.06em;text-transform:uppercase}
.stat .v{font-size:1.55rem;font-weight:680;letter-spacing:-.02em;margin-top:.25rem}
.stat .s{font-size:.8rem;color:var(--mut);margin-top:.15rem}
.bar{height:6px;background:#eeeef1;border-radius:99px;overflow:hidden;margin-top:.6rem}
.bar>div{height:100%;border-radius:99px;background:var(--acc);transition:width .6s ease}
.grid{display:grid;gap:1rem}@media(min-width:900px){.grid{grid-template-columns:1fr 1fr}}
table{border-collapse:collapse;width:100%}
td,th{padding:.42rem .2rem;border-bottom:1px solid #f0f0f3;text-align:left;font-size:.9rem;vertical-align:top}
tr:last-child td,tr:last-child th{border-bottom:0}
th{color:var(--mut);font-weight:500;width:44%}
.check{display:grid;gap:.5rem;font-size:.9rem}
.check .row{display:flex;justify-content:space-between;gap:1rem;border-bottom:1px solid #f0f0f3;padding-bottom:.45rem}
.check .row:last-child{border-bottom:0;padding-bottom:0}
.ic{font-weight:700}.ok{color:var(--ok)}.warn{color:var(--warn)}.bad{color:var(--bad)}
.btn{appearance:none;border:1px solid #111114;background:#111114;color:#fff;border-radius:999px;padding:.55rem 1.15rem;font-size:.87rem;font-weight:600;cursor:pointer}
.btn.ghost{background:#fff;color:var(--text);border-color:var(--line)}
.btn:active{transform:scale(.98)}
pre{margin:0;white-space:pre-wrap;word-break:break-word;font-size:.76rem;line-height:1.5;max-height:280px;overflow:auto;color:#3c3f47;font-family:ui-monospace,SFMono-Regular,Menlo,monospace}
.mut{color:var(--mut)}.small{font-size:.82rem}
footer{max-width:1180px;margin:0 auto;padding:0 1.4rem 2rem;color:var(--mut);font-size:.78rem;display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap}
canvas{width:100%;height:52px;display:block}
.empty{padding:2.2rem;text-align:center;color:var(--mut)}
</style></head><body>
<header><div class="hwrap">
<div class="brand"><div class="mark">DL</div><div><h1>DEVH DeviceLab</h1><div class="sub">Android diagnostics, in real time</div></div></div>
<div class="live"><span class="dot"></span><span id="status">connecting…</span></div>
</div></header>
<main>
<div class="pills" id="pills"></div>
<div class="hero">
<div class="card"><h2>Health score</h2><div class="scorewrap">
<div class="ring"><svg width="118" height="118"><circle cx="59" cy="59" r="52" fill="none" stroke="#eeeef1" stroke-width="9"/><circle id="ringfg" cx="59" cy="59" r="52" fill="none" stroke="#4f46e5" stroke-width="9" stroke-linecap="round" stroke-dasharray="326.7" stroke-dashoffset="326.7"/></svg><div class="num"><div><b id="score">–</b><br><span>OF 100</span></div></div></div>
<div class="comp" id="comp"><span>Waiting for a device…</span></div>
</div></div>
<div class="stats">
<div class="stat"><div class="k">Battery</div><div class="v" id="st-bat">–</div><div class="s" id="st-bat-s"></div><div class="bar"><div id="bar-bat" style="width:0%"></div></div></div>
<div class="stat"><div class="k">Storage free</div><div class="v" id="st-sto">–</div><div class="s" id="st-sto-s"></div><div class="bar"><div id="bar-sto" style="width:0%"></div></div></div>
<div class="stat"><div class="k">RAM used</div><div class="v" id="st-ram">–</div><div class="s" id="st-ram-s"></div><div class="bar"><div id="bar-ram" style="width:0%"></div></div></div>
<div class="stat"><div class="k">Android</div><div class="v" id="st-and">–</div><div class="s" id="st-and-s"></div></div>
</div>
</div>
<div class="grid">
<div class="card"><h2>Device</h2><div id="info" class="mut">—</div></div>
<div class="card"><h2>Security</h2><div id="security" class="mut">—</div></div>
<div class="card"><h2>Battery trend</h2><canvas id="chart" width="520" height="52"></canvas><div id="battery" class="small mut" style="margin-top:.6rem">—</div></div>
<div class="card"><h2>Performance</h2><div id="performance" class="mut">—</div></div>
</div>
<div class="card"><h2>Reports</h2>
<button class="btn" onclick="dl('json')">Download JSON report</button>
<button class="btn ghost" onclick="dl('html')">Download HTML report</button>
<span class="mut small" id="repmsg" style="margin-left:.7rem"></span></div>
<div class="card"><h2>Logcat — errors, live</h2><pre id="logcat" class="mut">—</pre></div>
</main>
<footer><span>DEVH DeviceLab · toolkit.team-nocturnal.com</span><span id="stamp"></span></footer>
<script>
const $=id=>document.getElementById(id);let serial=null,hist=[];
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function tbl(o){return '<table>'+Object.entries(o||{}).filter(([k,v])=>k!=='extra'&&k!=='raw'&&v!==null&&v!==''&&typeof v!=='object').map(([k,v])=>'<tr><th>'+esc(k)+'</th><td>'+esc(v)+'</td></tr>').join('')+'</table>'}
function row(label,val,cls){return '<div class="row"><span>'+esc(label)+'</span><span class="ic '+cls+'">'+esc(val)+'</span></div>'}
function draw(){const c=$('chart'),x=c.getContext('2d');x.clearRect(0,0,c.width,c.height);if(hist.length<2)return;
x.beginPath();hist.forEach((v,i)=>{const px=i/(59)*c.width,py=c.height-4-(v/100)*(c.height-8);i?x.lineTo(px,py):x.moveTo(px,py)});
x.strokeStyle='#4f46e5';x.lineWidth=2;x.stroke();x.lineTo((hist.length-1)/59*c.width,c.height);x.lineTo(0,c.height);x.closePath();x.fillStyle='rgba(79,70,229,.08)';x.fill()}
function render(s){
 const devs=s.devices||[];
 $('pills').innerHTML=devs.map(d=>'<button class="pill'+(d.serial===s.serial?' on':'')+'" onclick="pick(\''+esc(d.serial)+'\')">'+esc(d.model||d.serial)+' · '+esc(d.transport)+'</button>').join('');
 if(!s.serial){$('status').textContent='live · no device';$('info').innerHTML='<div class="empty">No device attached.<br>Connect a phone over USB or wireless ADB — this page updates itself.</div>';return}
 $('status').textContent='live · '+new Date().toLocaleTimeString();
 $('stamp').textContent='Updated '+new Date().toLocaleTimeString()+' · '+(s.device.model||s.serial);
 const h=s.health||{};$('score').textContent=h.score??'–';
 $('ringfg').style.strokeDashoffset=326.7-(326.7*((h.score||0)/100));
 $('ringfg').style.stroke=(h.score>=75)?'#0a9d58':(h.score>=55)?'#d97706':'#dc2626';
 $('comp').innerHTML=Object.values(h.components||{}).map(c=>'<span><b>'+c.points+'/'+c.max+'</b> · '+esc(c.note)+'</span>').join('')||'<span>—</span>';
 const b=s.battery||{};$('st-bat').textContent=(b.level_percent??'–')+'%';$('bar-bat').style.width=(b.level_percent||0)+'%';
 $('st-bat-s').textContent=[b.technology,b.temperature_c?b.temperature_c+'°C':null,(String(b.charging)==='true')?'charging':null].filter(Boolean).join(' · ');
 const dp=(s.storage||{}).data_partition||{};const used=parseInt(dp.use_percent)||0;
 $('st-sto').textContent=dp.use_percent?(100-used)+'%':'–';$('bar-sto').style.width=(100-used)+'%';$('st-sto-s').textContent=dp.available?dp.available+' available of '+dp.size:'';
 const p=s.performance||{};$('st-ram').textContent=(p.ram_used_percent??'–')+(p.ram_used_percent!=null?'%':'');$('bar-ram').style.width=(p.ram_used_percent||0)+'%';$('st-ram-s').textContent=p.ram_total?('of '+p.ram_total):'';
 $('st-and').textContent=s.device.android_version?('Android '+s.device.android_version):'–';$('st-and-s').textContent=s.device.api_level?('API '+s.device.api_level):'';
 $('info').innerHTML=tbl(s.device);
 const sec=s.security||{};
 $('security').innerHTML='<div class="check">'
 +row('Verified boot',sec.verified_boot_state||'—',sec.verified_boot_state==='green'?'ok':'warn')
 +row('Bootloader locked',sec.bootloader_locked==='1'?'Locked':(sec.bootloader_locked==='0'?'Unlocked':'—'),sec.bootloader_locked==='1'?'ok':'warn')
 +row('SELinux',sec.selinux||'—',String(sec.selinux).toLowerCase()==='enforcing'?'ok':'bad')
 +row('Encryption',sec.encryption_state||'—',sec.encryption_state==='encrypted'?'ok':'bad')
 +row('Security patch',sec.security_patch||'—',(sec.security_patch_age_days<=92)?'ok':'warn')
 +row('Root indicators',sec.root_indicators?'Found':'None',sec.root_indicators?'bad':'ok')
 +row('Developer options',sec.developer_options_enabled?'On':'Off',sec.developer_options_enabled?'warn':'ok')
 +'</div>';
 $('battery').textContent=[b.level_percent!=null?b.level_percent+'%':null,b.voltage_mv?b.voltage_mv+' mV':null,b.temperature_c?b.temperature_c+'°C':null,b.technology].filter(Boolean).join(' · ')||'—';
 if(b.level_percent!=null){hist.push(b.level_percent);if(hist.length>60)hist.shift();draw()}
 $('performance').innerHTML=tbl(p);
 $('logcat').textContent=(s.logcat&&s.logcat.length)?s.logcat.slice(-30).join('\n'):'No errors in recent logcat.';
}
function pick(s){serial=s;hist=[];connect()}
let es=null;
function connect(){if(es)es.close();es=new EventSource('/api/stream'+(serial?('?serial='+encodeURIComponent(serial)):''));
 es.onmessage=e=>{try{render(JSON.parse(e.data))}catch(_){}};es.onerror=()=>{$('status').textContent='reconnecting…'}}
async function dl(fmt){$('repmsg').textContent='Generating…';const r=await fetch('/api/report?format='+fmt+(serial?('&serial='+encodeURIComponent(serial)):''));if(!r.ok){$('repmsg').textContent='Report needs a device.';return}const b=await r.blob();const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='devicelab-report.'+(fmt==='html'?'html':'json');a.click();$('repmsg').textContent='Downloaded.'}
connect();
</script></body></html>"""


def snapshot(serial: str | None = None) -> dict:
    devices = [d.__dict__ for d in device_manager.list_devices()]
    ready = [d for d in devices if d["state"] == "device"]
    chosen = None
    if serial:
        chosen = next((d for d in ready if d["serial"] == serial), None)
    if chosen is None and ready:
        chosen = ready[0]
    if chosen is None:
        return {"devices": devices, "serial": None}
    s = chosen["serial"]
    battery = battery_mod.battery(s)
    battery.pop("raw", None)
    storage = storage_mod.storage(s)
    security = security_mod.security(s)
    return {
        "devices": devices,
        "serial": s,
        "device": adb_mod.device_info(s).to_dict(),
        "battery": battery,
        "hardware": hardware_mod.hardware(s),
        "storage": storage,
        "security": security,
        "performance": performance_mod.performance(s),
        "health": health_score(battery, storage, security),
        "logcat": logcat_mod.logcat(s, "error", 300),
    }


# --- Optional Basic Auth -------------------------------------------------
# When ~/.deploy-secrets/devicelab-web.pass exists, every route requires
# HTTP Basic Auth (user "admin", password from that file). This keeps the
# dashboard safe to expose through the Cloudflare Tunnel.
def _expected_auth_header() -> str | None:
    try:
        path = os.path.expanduser("~/.deploy-secrets/devicelab-web.pass")
        with open(path, encoding="utf-8") as fh:
            password = fh.read().strip()
    except OSError:
        return None
    if not password:
        return None
    token = base64.b64encode(f"admin:{password}".encode()).decode()
    return f"Basic {token}"


def _authorized(handler) -> bool:
    expected = _expected_auth_header()
    if expected is None:
        return True
    provided = handler.headers.get("Authorization", "")
    return hmac.compare_digest(provided, expected)


def _json(handler, data, status=200):
    body = json.dumps(data).encode()
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):  # quiet
        pass

    def do_GET(self):
        if not _authorized(self):
            body = b"Authentication required"
            self.send_response(401)
            self.send_header("WWW-Authenticate", 'Basic realm="DEVH DeviceLab"')
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        url = urlparse(self.path)
        qs = parse_qs(url.query)
        serial = (qs.get("serial") or [None])[0]
        try:
            if url.path == "/":
                body = PAGE.encode()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            elif url.path == "/api/stream":
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Connection", "keep-alive")
                self.end_headers()
                while True:
                    try:
                        payload = json.dumps(snapshot(serial))
                    except Exception as exc:
                        payload = json.dumps({"devices": [], "serial": None, "error": str(exc)})
                    self.wfile.write(f"data: {payload}\n\n".encode())
                    self.wfile.flush()
                    time.sleep(2)
            elif url.path == "/api/devices":
                _json(self, [d.__dict__ for d in device_manager.list_devices()])
            elif url.path == "/api/snapshot":
                _json(self, snapshot(serial))
            elif url.path == "/api/inspect":
                s = device_manager.select_device(serial).serial
                _json(self, adb_mod.device_info(s).to_dict())
            elif url.path == "/api/battery":
                s = device_manager.select_device(serial).serial
                data = battery_mod.battery(s)
                data.pop("raw", None)
                _json(self, data)
            elif url.path == "/api/hardware":
                s = device_manager.select_device(serial).serial
                _json(self, hardware_mod.hardware(s))
            elif url.path == "/api/storage":
                s = device_manager.select_device(serial).serial
                _json(self, storage_mod.storage(s))
            elif url.path == "/api/security":
                s = device_manager.select_device(serial).serial
                _json(self, security_mod.security(s))
            elif url.path == "/api/performance":
                s = device_manager.select_device(serial).serial
                _json(self, performance_mod.performance(s))
            elif url.path == "/api/health":
                snap = snapshot(serial)
                _json(self, snap.get("health") or {"error": "no device"}, 200 if snap.get("serial") else 503)
            elif url.path == "/api/partitions":
                s = device_manager.select_device(serial).serial
                _json(self, partitions_mod.partitions(s))
            elif url.path == "/api/logcat":
                s = device_manager.select_device(serial).serial
                _json(self, logcat_mod.logcat(s, (qs.get("level") or ["error"])[0], 300))
            elif url.path == "/api/report":
                data = collect_report.collect(serial)
                if (qs.get("format") or ["json"])[0] == "html":
                    body = html_report.render(data).encode()
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html")
                    self.send_header("Content-Disposition", "attachment; filename=devicelab-report.html")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                else:
                    _json(self, data)
            else:
                _json(self, {"error": "not found"}, 404)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as exc:
            try:
                _json(self, {"error": str(exc)}, 503)
            except Exception:
                pass


def main():
    parser = argparse.ArgumentParser(prog="devicelab-web")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"DEVH DeviceLab dashboard on http://{args.host}:{args.port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
