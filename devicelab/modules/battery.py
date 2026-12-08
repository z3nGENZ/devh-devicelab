from __future__ import annotations

from ..utils.parse import parse_key_value
from .adb import shell


def battery(serial: str) -> dict:
    raw = shell(serial, "dumpsys", "battery")
    parsed = parse_key_value(raw)
    def as_int(key):
        try:
            return int(parsed.get(key, ""))
        except ValueError:
            return None
    return {
        "level_percent": as_int("level"),
        "status": parsed.get("status"),
        "health": parsed.get("health"),
        "temperature_c": (as_int("temperature") or 0) / 10 or None,
        "voltage_mv": as_int("voltage"),
        "technology": parsed.get("technology"),
        "charging": parsed.get("powered") or parsed.get("AC powered") or parsed.get("USB powered"),
        "raw": raw,
    }
