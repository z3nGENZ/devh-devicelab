from __future__ import annotations

from .adb import shell


def packages(serial: str, third_party_only: bool = False) -> list[str]:
    args = ["pm", "list", "packages"] + (["-3"] if third_party_only else [])
    out = shell(serial, *args, timeout=60)
    return sorted(line.replace("package:", "") for line in out.splitlines() if line.startswith("package:"))
