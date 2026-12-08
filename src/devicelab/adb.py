from __future__ import annotations

from .runner import run

PROPS = [
    "ro.product.manufacturer", "ro.product.model", "ro.product.device",
    "ro.build.version.release", "ro.build.version.sdk",
    "ro.build.id", "ro.build.fingerprint", "ro.serialno",
]


def devices() -> list[dict]:
    out = run(["adb", "devices"]).stdout
    result = []
    for line in out.splitlines()[1:]:
        parts = line.split()
        if len(parts) >= 2:
            result.append({"serial": parts[0], "state": parts[1]})
    return result


def _adb(serial: str | None, *args: str) -> str:
    argv = ["adb"] + (["-s", serial] if serial else []) + list(args)
    return run(argv).stdout.strip()


def info(serial: str | None = None) -> dict:
    return {p: _adb(serial, "shell", "getprop", p) for p in PROPS}
