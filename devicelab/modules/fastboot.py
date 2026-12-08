from __future__ import annotations

from ..core.command_runner import run


def devices() -> list[dict]:
    res = run(["fastboot", "devices"])
    return [{"serial": p[0], "state": p[1]} for line in res.output.splitlines()
            if len(p := line.split()) >= 2]


def getvar(serial: str | None = None) -> dict:
    argv = ["fastboot"] + (["-s", serial] if serial else []) + ["getvar", "all"]
    res = run(argv, timeout=60)
    variables = {}
    for line in res.output.splitlines():
        if ":" in line:
            key, _, value = line.partition(":")
            variables[key.replace("(bootloader)", "").strip()] = value.strip()
    return variables


def bootloader_info(serial: str, adb_getprop) -> dict:
    """Bootloader / verified-boot facts from whichever interface exposes them."""
    return {
        "bootloader_version": adb_getprop(serial, "ro.bootloader"),
        "verified_boot_state": adb_getprop(serial, "ro.boot.verifiedbootstate"),
        "vbmeta_device_state": adb_getprop(serial, "ro.boot.vbmeta.device_state"),
        "flash_locked": adb_getprop(serial, "ro.boot.flash.locked"),
    }
