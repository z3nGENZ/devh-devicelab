from __future__ import annotations

from .adb import _adb


def diagnostics(serial: str | None = None) -> dict:
    return {
        "battery": _adb(serial, "shell", "dumpsys", "battery"),
        "storage": _adb(serial, "shell", "df", "/data"),
        "memory": _adb(serial, "shell", "cat", "/proc/meminfo"),
        "uptime": _adb(serial, "shell", "uptime"),
        "cpu": _adb(serial, "shell", "cat", "/proc/cpuinfo"),
    }
