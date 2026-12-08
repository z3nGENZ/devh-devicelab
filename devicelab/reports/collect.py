"""Collect a complete diagnostic dataset for one device."""
from __future__ import annotations

from datetime import datetime, timezone

from .. import __version__
from ..core.device_manager import select_device
from ..modules import adb, battery, fastboot, hardware, packages, partitions, storage


def collect(serial: str | None = None) -> dict:
    device = select_device(serial)
    s = device.serial
    return {
        "tool": "DEVH DeviceLab", "version": __version__,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "device": adb.device_info(s).to_dict(),
        "hardware": hardware.hardware(s),
        "battery": {k: v for k, v in battery.battery(s).items() if k != "raw"},
        "storage": storage.storage(s),
        "bootloader": fastboot.bootloader_info(s, adb.getprop),
        "partitions": partitions.partitions(s),
        "packages_count": len(packages.packages(s)),
    }
