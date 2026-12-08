from __future__ import annotations

import json
from pathlib import Path


def render(data: dict) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False)


def write(data: dict, path: str) -> None:
    Path(path).write_text(render(data), encoding="utf-8")
