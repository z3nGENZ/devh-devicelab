from __future__ import annotations

from .adb import getprop, shell


def hardware(serial: str) -> dict:
    cpuinfo = shell(serial, "cat", "/proc/cpuinfo")
    cores = cpuinfo.count("processor")
    meminfo = shell(serial, "cat", "/proc/meminfo")
    mem = {}
    for line in meminfo.splitlines():
        if ":" in line:
            k, _, v = line.partition(":")
            if k.strip() in ("MemTotal", "MemAvailable", "SwapTotal"):
                mem[k.strip()] = v.strip()
    return {
        "soc": getprop(serial, "ro.board.platform"),
        "hardware": getprop(serial, "ro.hardware"),
        "abi": getprop(serial, "ro.product.cpu.abi"),
        "cpu_cores": cores,
        "memory": mem,
    }
