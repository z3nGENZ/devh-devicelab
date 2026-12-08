from __future__ import annotations

from .adb import _adb


def partitions(serial: str | None = None) -> list[dict]:
    """Partition name -> block device, via /dev/block/by-name (root not required
    for the listing on most devices; sizes need root and are best-effort)."""
    out = _adb(serial, "shell", "ls", "-l", "/dev/block/by-name")
    result = []
    for line in out.splitlines():
        if "->" in line:
            parts = line.split()
            name, target = parts[-3], parts[-1]
            result.append({"name": name, "target": target})
    return result
