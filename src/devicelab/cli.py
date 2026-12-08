from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__, adb, diagnostics, fastboot, firmware, partitions, report
from .runner import ToolNotFound, run, which


def _print_json(data) -> None:
    print(json.dumps(data, indent=2))


def cmd_doctor(_args) -> int:
    ok = True
    for tool in ("adb", "fastboot"):
        path = which(tool)
        if not path:
            print(f"{tool}: NOT FOUND on PATH")
            ok = False
            continue
        version = (run([tool, "--version"]).stdout or run([tool, "version"]).stdout).splitlines()
        print(f"{tool}: {path} | {version[0] if version else 'version unknown'}")
    print(f"devicelab: {__version__}")
    return 0 if ok else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="devicelab", description="Android device research toolkit")
    p.add_argument("--version", action="version", version=f"devicelab {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("doctor", help="Check adb / fastboot availability").set_defaults(fn=cmd_doctor)

    pa = sub.add_parser("adb", help="ADB commands")
    paa = pa.add_subparsers(dest="sub", required=True)
    paa.add_parser("devices").set_defaults(fn=lambda a: _print_json(adb.devices()) or 0)
    pi = paa.add_parser("info"); pi.add_argument("--serial")
    pi.set_defaults(fn=lambda a: _print_json(adb.info(a.serial)) or 0)

    pf = sub.add_parser("fastboot", help="Fastboot commands")
    pfa = pf.add_subparsers(dest="sub", required=True)
    pfa.add_parser("devices").set_defaults(fn=lambda a: _print_json(fastboot.devices()) or 0)
    pfi = pfa.add_parser("info"); pfi.add_argument("--serial")
    pfi.set_defaults(fn=lambda a: _print_json(fastboot.info(a.serial)) or 0)

    pp = sub.add_parser("partitions", help="Partition information via ADB")
    pp.add_argument("--serial")
    pp.set_defaults(fn=lambda a: _print_json(partitions.partitions(a.serial)) or 0)

    pd = sub.add_parser("diagnostics", help="Device diagnostics via ADB")
    pd.add_argument("--serial")
    pd.set_defaults(fn=lambda a: _print_json(diagnostics.diagnostics(a.serial)) or 0)

    pfw = sub.add_parser("firmware", help="Firmware inspection")
    pfwa = pfw.add_subparsers(dest="sub", required=True)
    pin = pfwa.add_parser("inspect"); pin.add_argument("path")
    pin.set_defaults(fn=lambda a: _print_json(firmware.inspect(a.path)) or 0)

    pr = sub.add_parser("report", help="Generate an automated device report")
    pr.add_argument("--serial"); pr.add_argument("--format", choices=["md", "json"], default="md")
    pr.add_argument("--output")
    def _report(a):
        text = report.render(report.collect(a.serial), a.format)
        if a.output:
            Path(a.output).write_text(text, encoding="utf-8")
            print(f"Report written to {a.output}")
        else:
            print(text)
        return 0
    pr.set_defaults(fn=_report)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return int(args.fn(args) or 0)
    except ToolNotFound as exc:
        print(f"error: {exc}. Install Android platform-tools and retry.", file=sys.stderr)
        return 2
    except FileNotFoundError as exc:
        print(f"error: file not found: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
