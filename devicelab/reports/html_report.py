from __future__ import annotations

import html
from pathlib import Path

CSS = "body{font-family:system-ui,sans-serif;margin:2rem;background:#0f1115;color:#e8e8e8}h1{color:#ffb37a}table{border-collapse:collapse;margin:1rem 0}td,th{border:1px solid #333;padding:.4rem .8rem;text-align:left}pre{background:#1a1d24;padding:1rem;overflow:auto;border-radius:8px}"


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
    return f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>DEVH DeviceLab Report</title><style>{CSS}</style></head><body><h1>DEVH DeviceLab Report</h1>{body}</body></html>"


def write(data: dict, path: str) -> None:
    Path(path).write_text(render(data), encoding="utf-8")
