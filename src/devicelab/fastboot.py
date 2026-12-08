from __future__ import annotations

from .runner import run


def devices() -> list[dict]:
    # fastboot writes device list to stderr
    res = run(["fastboot", "devices"])
    result = []
    for line in (res.stdout + res.stderr).splitlines():
        parts = line.split()
        if len(parts) >= 2:
            result.append({"serial": parts[0], "state": parts[1]})
    return result


def info(serial: str | None = None) -> dict:
    argv = ["fastboot"] + (["-s", serial] if serial else []) + ["getvar", "all"]
    res = run(argv, timeout=60)
    variables = {}
    for line in (res.stderr + res.stdout).splitlines():
        if ":" in line:
            key, _, value = line.partition(":")
            variables[key.strip().lstrip("(bootloader) ").strip()] = value.strip()
    return variables
