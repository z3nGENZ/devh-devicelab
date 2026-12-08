"""Common device information schema shared by modules and reports."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass
class DeviceInfo:
    serial: str = ""
    manufacturer: str = ""
    model: str = ""
    device: str = ""
    android_version: str = ""
    api_level: str = ""
    build_id: str = ""
    fingerprint: str = ""
    abi: str = ""
    bootloader: str = ""
    verified_boot_state: str = ""
    extra: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)
