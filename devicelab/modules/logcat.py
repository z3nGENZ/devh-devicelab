"""Logcat collection and level filtering."""
from __future__ import annotations

import subprocess

from .adb import shell

LEVELS = {"verbose": "V", "debug": "D", "info": "I", "warning": "W", "error": "E", "fatal": "F"}
ORDER = "VDIWEF"


def filter_logcat(text: str, level: str = "error") -> list[str]:
    """Keep lines at or above `level`. Logcat brief format: X/Tag( pid): msg"""
    minimum = LEVELS[level.lower()]
    kept = []
    for line in text.splitlines():
        if len(line) >= 2 and line[1] == "/" and line[0] in ORDER:
            if ORDER.index(line[0]) >= ORDER.index(minimum):
                kept.append(line)
        elif kept:
            kept.append(line)  # continuation line
    return kept


def logcat(serial: str, level: str = "error", lines: int = 500) -> list[str]:
    raw = shell(serial, "logcat", "-d", "-t", str(lines), timeout=60)
    return filter_logcat(raw, level)


def stream_logcat(serial: str, level: str = "error"):
    """Yield filtered logcat lines live, as the device produces them."""
    minimum = LEVELS[level.lower()]
    proc = subprocess.Popen(["adb", "-s", serial, "logcat", "-v", "brief"],
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, shell=False)
    try:
        assert proc.stdout is not None
        for line in proc.stdout:
            line = line.rstrip("\n")
            if len(line) >= 2 and line[1] == "/" and line[0] in ORDER:
                if ORDER.index(line[0]) >= ORDER.index(minimum):
                    yield line
            else:
                yield line
    finally:
        proc.terminate()
