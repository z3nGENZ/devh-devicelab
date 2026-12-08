"""DEVH DeviceLab CLI (Typer + Rich)."""
from __future__ import annotations

import json

import typer
from rich.console import Console
from rich.table import Table

from . import __version__
from .core import device_manager
from .core.command_runner import run, which
from .modules import adb as adb_mod
from .modules import battery as battery_mod
from .modules import fastboot as fastboot_mod
from .modules import firmware as firmware_mod
from .modules import hardware as hardware_mod
from .modules import logcat as logcat_mod
from .modules import packages as packages_mod
from .modules import partitions as partitions_mod
from .modules import storage as storage_mod
from .reports import collect as collect_report
from .reports import html_report, json_report

app = typer.Typer(help="DEVH DeviceLab - Android diagnostics and management for Linux")
console = Console()


def _fail(exc: Exception):
    console.print(f"[red]error:[/red] {exc}")
    raise typer.Exit(code=1)


def _serial(serial: str | None) -> str:
    try:
        return device_manager.select_device(serial).serial
    except Exception as exc:
        _fail(exc)


@app.command()
def doctor():
    """Check adb / fastboot availability."""
    for tool in ("adb", "fastboot"):
        path = which(tool)
        if not path:
            console.print(f"[red]{tool}: NOT FOUND[/red]")
            continue
        version = run([tool, "--version"]).output.splitlines()
        console.print(f"[green]{tool}[/green]: {path} | {version[0] if version else ''}")
    console.print(f"devicelab: {__version__}")


@app.command()
def devices():
    """List detected Android devices (USB and wireless)."""
    try:
        found = device_manager.list_devices()
    except Exception as exc:
        _fail(exc)
    if not found:
        console.print("No devices detected.")
        return
    table = Table("Serial", "State", "Transport", "Model")
    for d in found:
        table.add_row(d.serial, d.state, d.transport, d.model)
    console.print(table)


@app.command()
def connect(address: str):
    """Connect to a wireless ADB device, e.g. 192.168.1.20:5555"""
    try:
        console.print(device_manager.connect(address))
    except Exception as exc:
        _fail(exc)


@app.command()
def disconnect(address: str = typer.Argument(None)):
    """Disconnect wireless ADB device(s)."""
    try:
        console.print(device_manager.disconnect(address))
    except Exception as exc:
        _fail(exc)


@app.command()
def inspect(serial: str = typer.Option(None, "--serial")):
    """Show full device information."""
    s = _serial(serial)
    try:
        info = adb_mod.device_info(s)
    except Exception as exc:
        _fail(exc)
    table = Table("Field", "Value")
    for k, v in info.to_dict().items():
        if k != "extra":
            table.add_row(k, str(v))
    console.print(table)


@app.command()
def hardware(serial: str = typer.Option(None, "--serial")):
    """CPU and memory information."""
    s = _serial(serial)
    console.print_json(json=json.dumps(hardware_mod.hardware(s)))


@app.command()
def battery(serial: str = typer.Option(None, "--serial")):
    """Battery information."""
    s = _serial(serial)
    table = Table("Field", "Value")
    for k, v in battery_mod.battery(s).items():
        if k != "raw":
            table.add_row(k, str(v))
    console.print(table)


@app.command()
def storage(serial: str = typer.Option(None, "--serial")):
    """Storage information."""
    s = _serial(serial)
    console.print_json(json=json.dumps(storage_mod.storage(s)))


@app.command()
def packages(serial: str = typer.Option(None, "--serial"),
             third_party: bool = typer.Option(False, "--third-party")):
    """List installed packages."""
    s = _serial(serial)
    for pkg in packages_mod.packages(s, third_party):
        console.print(pkg)


@app.command()
def logcat(serial: str = typer.Option(None, "--serial"),
           level: str = typer.Option("error", "--level"),
           lines: int = typer.Option(500, "--lines")):
    """Collect logcat filtered by level (verbose|debug|info|warning|error|fatal)."""
    s = _serial(serial)
    for line in logcat_mod.logcat(s, level, lines):
        console.print(line)


@app.command()
def partitions(serial: str = typer.Option(None, "--serial")):
    """Partition metadata, where permitted."""
    s = _serial(serial)
    table = Table("Partition", "Target")
    for p in partitions_mod.partitions(s):
        table.add_row(p["name"], p["target"])
    console.print(table)


@app.command()
def fastboot(serial: str = typer.Option(None, "--serial")):
    """Bootloader and verified boot status, where exposed."""
    s = _serial(serial)
    console.print_json(json=json.dumps(fastboot_mod.bootloader_info(s, adb_mod.getprop)))


def _firmware_inspect(path: str):
    """Inspect a firmware archive: hashes, entries, build.prop."""
    try:
        console.print_json(json=json.dumps(firmware_mod.inspect(path)))
    except Exception as exc:
        _fail(exc)


firmware_app = typer.Typer(help="Firmware inspection")
firmware_app.command(name="inspect")(_firmware_inspect)
app.add_typer(firmware_app, name="firmware")


@app.command()
def report(serial: str = typer.Option(None, "--serial"),
           format: str = typer.Option("json", "--format"),
           output: str = typer.Option(None, "--output")):
    """Generate a complete diagnostic report (json | html)."""
    try:
        data = collect_report.collect(serial)
    except Exception as exc:
        _fail(exc)
    if format == "html":
        text, default_name = html_report.render(data), "devicelab-report.html"
    else:
        text, default_name = json_report.render(data), "devicelab-report.json"
    target = output or default_name
    with open(target, "w", encoding="utf-8") as fh:
        fh.write(text)
    console.print(f"Report written to {target}")


if __name__ == "__main__":
    app()
