"""DEVH DeviceLab web dashboard.

Serves a live dashboard and a small JSON API backed by the real toolkit
modules, so the website works in real time against devices attached to
this machine (USB or wireless ADB).

Run:  python -m devicelab.webapp --host 0.0.0.0 --port 8080
Stdlib only (http.server); no extra dependencies.
"""
from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from .core import device_manager
from .modules import adb as adb_mod
from .modules import battery as battery_mod
from .modules import hardware as hardware_mod
from .modules import logcat as logcat_mod
from .modules import partitions as partitions_mod
from .modules import storage as storage_mod
from .reports import collect as collect_report
from .reports import html_report

PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>DEVH DeviceLab — Live Dashboard</title>
<style>
:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;font-family:system-ui,sans-serif;background:#0f1115;color:#e8e8e8}
header{padding:1.2rem 1.5rem;background:#171a21;border-bottom:1px solid #262b36;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:.5rem}
h1{margin:0;font-size:1.4rem;color:#ffb37a}.sub{color:#9aa3b2;font-size:.9rem}
.live{display:flex;align-items:center;gap:.5rem;color:#9aa3b2;font-size:.85rem}.dot{width:10px;height:10px;border-radius:50%;background:#3ddc84;box-shadow:0 0 8px #3ddc84;animation:pulse 1.6s infinite}
@keyframes pulse{50%{opacity:.4}}
main{padding:1.5rem;display:grid;gap:1rem;max-width:1100px;margin:0 auto}
.card{background:#171a21;border:1px solid #262b36;border-radius:12px;padding:1rem 1.2rem}
.card h2{margin:.2rem 0 .8rem;font-size:1.05rem;color:#ffb37a}
table{border-collapse:collapse;width:100%}td,th{padding:.35rem .6rem;border-bottom:1px solid #232833;text-align:left;font-size:.92rem}th{color:#9aa3b2;font-weight:500;width:40%}
.bar{height:10px;background:#232833;border-radius:6px;overflow:hidden}.bar>div{height:100%;background:#3ddc84}
button{background:#ff8c42;border:0;color:#14100c;padding:.5rem 1rem;border-radius:8px;font-weight:600;cursor:pointer}
.mut{color:#9aa3b2}.err{color:#ff7a7a}pre{white-space:pre-wrap;word-break:break-word;font-size:.8rem;max-height:260px;overflow:auto}
.grid{display:grid;gap:1rem}@media(min-width:800px){.grid{grid-template-columns:1fr 1fr}}
</style></head><body>
<header><div><h1>DEVH DeviceLab</h1><div class="sub">Android diagnostics &amp; management — toolkit.team-nocturnal.com</div></div>
<div class="live"><span class="dot"></span><span id="status">live — checking devices…</span></div></header>
<main>
<div class="card"><h2>Connected devices</h2><div id="devices" class="mut">Loading…</div></div>
<div class="grid">
<div class="card"><h2>Device information</h2><div id="info" class="mut">—</div></div>
<div class="card"><h2>Battery</h2><div id="battery" class="mut">—</div></div>
<div class="card"><h2>Hardware</h2><div id="hardware" class="mut">—</div></div>
<div class="card"><h2>Storage</h2><div id="storage" class="mut">—</div></div>
</div>
<div class="card"><h2>Reports</h2><button onclick="dl('json')">Download JSON report</button>
<button onclick="dl('html')">Download HTML report</button>
<span class="mut" id="repmsg" style="margin-left:.6rem"></span></div>
<div class="card"><h2>Logcat (errors, live)</h2><pre id="logcat" class="mut">—</pre></div>
</main>
<script>
const $=id=>document.getElementById(id);
function tbl(obj){return '<table>'+Object.entries(obj).filter(([k])=>k!=='extra'&&k!=='raw').map(([k,v])=>'<tr><th>'+k+'</th><td>'+(typeof v==='object'?JSON.stringify(v):v)+'</td></tr>').join('')+'</table>'}
async function tick(){
 try{
  const devs=await (await fetch('/api/devices')).json();
  if(!devs.length){$('devices').innerHTML='<span class="mut">No device attached. Connect a phone to this machine over USB, or use wireless ADB — this page updates itself every 3 seconds.</span>';$('status').textContent='live — no device';return}
  $('devices').innerHTML='<table>'+devs.map(d=>'<tr><th>'+d.serial+'</th><td>'+d.state+' · '+d.transport+(d.model?' · '+d.model:'')+'</td></tr>').join('')+'</table>';
  $('status').textContent='live — updated '+new Date().toLocaleTimeString();
  const [info,bat,hw,st,lg]=await Promise.all(['/api/inspect','/api/battery','/api/hardware','/api/storage','/api/logcat?level=error'].map(u=>fetch(u).then(r=>r.json()).catch(()=>({}))));
  if(info&&!info.error)$('info').innerHTML=tbl(info);
  if(bat&&!bat.error){$('battery').innerHTML='<div class="bar"><div style="width:'+(bat.level_percent||0)+'%"></div></div><p>'+(bat.level_percent??'—')+'% · '+(bat.technology||'')+(bat.temperature_c?' · '+bat.temperature_c+'°C':'')+'</p>'}
  if(hw&&!hw.error)$('hardware').innerHTML=tbl(hw);
  if(st&&!st.error)$('storage').innerHTML=tbl(st.data_partition||{});
  if(Array.isArray(lg))$('logcat').textContent=lg.slice(-30).join('\n')||'No errors in recent logcat.';
 }catch(e){$('status').textContent='live — reconnecting…'}
}
async function dl(fmt){$('repmsg').textContent='Generating…';const r=await fetch('/api/report?format='+fmt);if(!r.ok){$('repmsg').innerHTML='<span class="err">No device attached — report needs a device.</span>';return}const b=await r.blob();const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='devicelab-report.'+(fmt==='html'?'html':'json');a.click();$('repmsg').textContent='Report downloaded.'}
tick();setInterval(tick,3000);
</script></body></html>"""


def _json(handler, data, status=200):
    body = json.dumps(data).encode()
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # quiet
        pass

    def do_GET(self):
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
            elif url.path == "/api/devices":
                _json(self, [d.__dict__ for d in device_manager.list_devices()])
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
        except Exception as exc:
            _json(self, {"error": str(exc)}, 503)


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
