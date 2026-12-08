"""ADB wrapper: properties and shell access for one device."""
from __future__ import annotations

import subprocess

from ..core.command_runner import run
from ..core.schema import DeviceInfo

PROPS = {
    "manufacturer": "ro.product.manufacturer",
    "model": "ro.product.model",
    "device": "ro.product.device",
    "android_version": "ro.build.version.release",
    "api_level": "ro.build.version.sdk",
    "build_id": "ro.build.id",
    "fingerprint": "ro.build.fingerprint",
    "abi": "ro.product.cpu.abi",
    "bootloader": "ro.bootloader",
    "verified_boot_state": "ro.boot.verifiedbootstate",
}


def shell(serial: str, *args: str, timeout: int = 30) -> str:
    return run(["adb", "-s", serial, "shell", *args], timeout=timeout).stdout.strip()


def getprop(serial: str, prop: str) -> str:
    return shell(serial, "getprop", prop)


def device_info(serial: str) -> DeviceInfo:
    values = {field: getprop(serial, prop) for field, prop in PROPS.items()}
    return DeviceInfo(serial=serial, **values)


def screenshot(serial: str, path: str) -> str:
    """Capture the device screen to a PNG file via exec-out (binary safe)."""
    with open(path, "wb") as fh:
        proc = subprocess.run(["adb", "-s", serial, "exec-out", "screencap", "-p"],
                              stdout=fh, stderr=subprocess.PIPE, timeout=60, shell=False)
    if proc.returncode != 0:
        raise RuntimeError(f"screencap failed: {proc.stderr.decode(errors='replace').strip()}")
    return path
