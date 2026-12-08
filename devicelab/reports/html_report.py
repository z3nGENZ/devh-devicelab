from __future__ import annotations

import html
from pathlib import Path

CSS = "body{font-family:-apple-system,'Segoe UI',Inter,Roboto,sans-serif;margin:0;background:#f7f7f8;color:#111114}main{max-width:860px;margin:0 auto;padding:2.4rem 1.4rem}h1{font-size:1.5rem;letter-spacing:-.02em;margin:0 0 .3rem}h2{font-size:.8rem;letter-spacing:.08em;text-transform:uppercase;color:#6b6f7a;margin:1.6rem 0 .5rem}table{border-collapse:collapse;width:100%;background:#fff;border:1px solid #e8e8ec;border-radius:14px;overflow:hidden}td,th{padding:.5rem .9rem;border-bottom:1px solid #f0f0f3;text-align:left;font-size:.92rem}th{color:#6b6f7a;font-weight:500;width:38%}pre{background:#fff;border:1px solid #e8e8ec;padding:1rem;overflow:auto;border-radius:14px}ul{background:#fff;border:1px solid #e8e8ec;border-radius:14px;padding:.8rem 1.6rem}"


def _section(title: str, value) -> str:
    if isinstance(value, dict):
        rows = "".join(f"<tr><th>{html.escape(str(k))}</th><td>{html.escape(str(v))}</td></tr>"
                       for k, v in value.items() if k != "raw")
        return f"<h2>{html.escape(title)}</h2><table>{rows}</table>"
    if isinstance(value, list):
        items = "".join(f"<li>{html.escape(str(v))}</li>" for v in value)
        return f"<h2>{html.escape(title)}</h2><ul>{items}</ul>"
    return f"<h2>{html.escape(title)}</h2><pre>{html.escape(str(value))}</pre>"


def render(data: dict) -> str:
    body = "".join(_section(k, v) for k, v in data.items())
    return f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>DEVH DeviceLab Report</title><style>{CSS}</style></head><body><main><h1>DEVH DeviceLab Report</h1>{body}</main></body></html>"


def write(data: dict, path: str) -> None:
    Path(path).write_text(render(data), encoding="utf-8")
