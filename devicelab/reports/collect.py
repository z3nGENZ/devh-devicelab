"""Collect a complete diagnostic dataset for one device."""
from __future__ import annotations

from datetime import datetime, timezone

from .. import __version__
from ..core.device_manager import select_device
from ..core.scoring import health_score
from ..modules import adb, battery, fastboot, hardware, packages, partitions, performance, security, storage


def collect(serial: str | None = None) -> dict:
    device = select_device(serial)
    s = device.serial
    bat = {k: v for k, v in battery.battery(s).items() if k != "raw"}
    sto = storage.storage(s)
    sec = security.security(s)
    score = health_score(bat, sto, sec)
    return {
        "tool": "DEVH DeviceLab", "version": __version__,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "device": adb.device_info(s).to_dict(),
        "hardware": hardware.hardware(s),
        "battery": bat,
        "storage": sto,
        "bootloader": fastboot.bootloader_info(s, adb.getprop),
        "partitions": partitions.partitions(s),
        "packages_count": len(packages.packages(s)),
        "security": sec,
        "performance": performance.performance(s),
        "health_score": {"score": score["score"], "max": score["max"], "grade": score["grade"],
                         "components": {k: f"{v['points']}/{v['max']} - {v['note']}" for k, v in score["components"].items()}},
    }
