from __future__ import annotations

from .adb import shell


def partitions(serial: str) -> list[dict]:
    out = shell(serial, "ls", "-l", "/dev/block/by-name")
    result = []
    for line in out.splitlines():
        if "->" in line:
            parts = line.split()
            result.append({"name": parts[-3], "target": parts[-1]})
    return result
