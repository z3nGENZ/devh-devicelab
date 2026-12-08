from __future__ import annotations

import json
from datetime import datetime, timezone

from . import __version__, adb, diagnostics, partitions


def collect(serial: str | None = None) -> dict:
    return {
        "tool": "devh-devicelab", "version": __version__,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "device": adb.info(serial),
        "partitions": partitions.partitions(serial),
        "diagnostics": diagnostics.diagnostics(serial),
    }


def to_markdown(data: dict) -> str:
    lines = [
        "# DeviceLab Report", "",
        f"Generated: {data['generated_at']}", "",
        "## Device", "",
    ]
    lines += [f"- **{k}**: {v}" for k, v in data["device"].items()]
    lines += ["", "## Partitions", ""]
    lines += [f"- {p['name']} -> {p['target']}" for p in data["partitions"]] or ["- none found"]
    lines += ["", "## Diagnostics", ""]
    for key, value in data["diagnostics"].items():
        lines += [f"### {key}", "", "```", str(value), "```", ""]
    return "\n".join(lines)


def render(data: dict, fmt: str) -> str:
    return json.dumps(data, indent=2) if fmt == "json" else to_markdown(data)
