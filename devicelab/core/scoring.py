"""Device health score: a transparent 0-100 score from real signals.

Every component is reported with its points so the score is explainable,
not a black box.
"""
from __future__ import annotations


def _storage_free_percent(storage: dict) -> float | None:
    part = (storage or {}).get("data_partition") or {}
    use = (part.get("use_percent") or "").rstrip("%")
    try:
        return 100 - int(use)
    except ValueError:
        return None


def health_score(battery: dict, storage: dict, security: dict) -> dict:
    parts: dict[str, dict] = {}

    level = (battery or {}).get("level_percent")
    health_code = str((battery or {}).get("health") or "")
    if level is None:
        parts["battery_level"] = {"points": 0, "max": 20, "note": "battery level unknown"}
    else:
        pts = 20 if level >= 50 else 15 if level >= 25 else 8 if level >= 10 else 3
        parts["battery_level"] = {"points": pts, "max": 20, "note": f"battery at {level}%"}
    parts["battery_health"] = (
        {"points": 10, "max": 10, "note": "battery health good"}
        if health_code == "2"
        else {"points": 4, "max": 10, "note": f"battery health code {health_code or 'unknown'}"}
    )

    free = _storage_free_percent(storage)
    if free is None:
        parts["storage"] = {"points": 0, "max": 20, "note": "storage unknown"}
    else:
        pts = 20 if free >= 30 else 15 if free >= 20 else 10 if free >= 10 else 4
        parts["storage"] = {"points": pts, "max": 20, "note": f"{free}% storage free"}

    vb = (security or {}).get("verified_boot_state")
    parts["verified_boot"] = (
        {"points": 15, "max": 15, "note": "verified boot green (locked, untampered)"}
        if vb == "green"
        else {"points": 5 if vb else 0, "max": 15, "note": f"verified boot state {vb or 'unknown'}"}
    )
    selinux = ((security or {}).get("selinux") or "").lower()
    parts["selinux"] = (
        {"points": 10, "max": 10, "note": "SELinux enforcing"}
        if selinux == "enforcing"
        else {"points": 0, "max": 10, "note": f"SELinux {selinux or 'unknown'}"}
    )
    enc = (security or {}).get("encryption_state")
    parts["encryption"] = (
        {"points": 10, "max": 10, "note": "storage encrypted"}
        if enc == "encrypted"
        else {"points": 0, "max": 10, "note": f"encryption state {enc or 'unknown'}"}
    )
    age = (security or {}).get("security_patch_age_days")
    if age is None:
        parts["security_patch"] = {"points": 0, "max": 15, "note": "security patch level unknown"}
    else:
        pts = 15 if age <= 92 else 11 if age <= 183 else 7 if age <= 365 else 3
        parts["security_patch"] = {"points": pts, "max": 15, "note": f"security patch is {age} days old"}

    total = sum(p["points"] for p in parts.values())
    maximum = sum(p["max"] for p in parts.values())
    grade = "Excellent" if total >= 90 else "Good" if total >= 75 else "Fair" if total >= 55 else "Needs attention"
    return {"score": total, "max": maximum, "grade": grade, "components": parts}
