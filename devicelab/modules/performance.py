"""Performance snapshot: CPU, memory usage, uptime and thermal state."""
from __future__ import annotations

from .adb import getprop, shell


def _meminfo(serial: str) -> dict:
    mem = {}
    for line in shell(serial, "cat", "/proc/meminfo").splitlines():
        if ":" in line:
            k, _, v = line.partition(":")
            mem[k.strip()] = v.strip()
    return mem


def _kb(value: str | None) -> int | None:
    try:
        return int((value or "").split()[0])
    except Exception:
        return None


def performance(serial: str) -> dict:
    mem = _meminfo(serial)
    total = _kb(mem.get("MemTotal"))
    avail = _kb(mem.get("MemAvailable"))
    used_pct = None
    if total and avail is not None:
        used_pct = round(100 * (total - avail) / total, 1)
    uptime_raw = ""
    try:
        uptime_raw = shell(serial, "cat", "/proc/uptime").split()[0]
        uptime_s = int(float(uptime_raw))
    except Exception:
        uptime_s = None
    load = ""
    try:
        load = shell(serial, "cat", "/proc/loadavg")
    except Exception:
        pass
    max_freq = None
    try:
        max_freq = _kb(shell(serial, "cat", "/sys/devices/system/cpu/cpu0/cpufreq/cpuinfo_max_freq"))
    except Exception:
        pass
    return {
        "soc": getprop(serial, "ro.board.platform"),
        "hardware": getprop(serial, "ro.hardware"),
        "cpu_cores": shell(serial, "cat", "/proc/cpuinfo").count("processor"),
        "cpu_max_freq_khz": max_freq,
        "ram_total": mem.get("MemTotal"),
        "ram_available": mem.get("MemAvailable"),
        "ram_used_percent": used_pct,
        "swap_total": mem.get("SwapTotal"),
        "uptime_seconds": uptime_s,
        "load_average": load,
    }
