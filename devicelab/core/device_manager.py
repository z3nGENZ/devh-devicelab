"""Device enumeration and USB / wireless connection management."""
from __future__ import annotations

from dataclasses import dataclass

from .command_runner import run


@dataclass
class Device:
    serial: str
    state: str
    transport: str = "usb"
    model: str = ""

    @property
    def ready(self) -> bool:
        return self.state == "device"


def list_devices() -> list[Device]:
    out = run(["adb", "devices", "-l"]).stdout
    devices = []
    for line in out.splitlines()[1:]:
        parts = line.split()
        if len(parts) < 2:
            continue
        serial, state = parts[0], parts[1]
        model = ""
        for part in parts[2:]:
            if part.startswith("model:"):
                model = part.split(":", 1)[1].replace("_", " ")
        transport = "wireless" if ":" in serial else "usb"
        devices.append(Device(serial, state, transport, model))
    return devices


def select_device(serial: str | None = None) -> Device:
    devices = list_devices()
    if serial:
        for dev in devices:
            if dev.serial == serial:
                return dev
        raise RuntimeError(f"device {serial} not found")
    ready = [d for d in devices if d.ready]
    if not ready:
        raise RuntimeError("no authorized Android device found (check USB / wireless ADB)")
    return ready[0]


def connect(address: str) -> str:
    return run(["adb", "connect", address]).output.strip()


def disconnect(address: str | None = None) -> str:
    argv = ["adb", "disconnect"] + ([address] if address else [])
    return run(argv).output.strip()
