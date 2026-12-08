# devh-devicelab

A complete Android device research toolkit with a Linux CLI interface.

Wraps ADB and Fastboot behind one consistent, scriptable command line for
device research: firmware inspection, diagnostics, partition information
and automated reports.

## Status

Scaffold / CLI skeleton (v0.1.0). Core commands are wired and tested with
mocked ADB/Fastboot output. Live-device behaviour is read-only by default.

## Requirements

- Linux
- Python 3.10+
- Android platform-tools (`adb`, `fastboot`) on PATH for live device work

## Install (dev mode)

```bash
git clone <your-repo-url> devh-devicelab
cd devh-devicelab
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
devicelab --help
```

No third-party Python dependencies: stdlib only.

## Quick start

```bash
devicelab doctor                 # check adb / fastboot availability + versions
devicelab adb devices            # list ADB devices
devicelab adb info               # properties of the (first) ADB device
devicelab fastboot devices       # list Fastboot devices
devicelab fastboot info          # bootloader variables (getvar all)
devicelab partitions             # partition table via /dev/block/by-name
devicelab diagnostics            # battery, storage, memory, uptime
devicelab firmware inspect fw.zip
devicelab report --format md --output report.md
```

Use `--serial <serial>` on device commands when more than one device is attached.

## Safety

- Read-only by default. No flashing, wiping, unlocking or reboot-to-write
  commands are exposed in the skeleton.
- Every external call goes through one runner module, is timed out, and
  never uses a shell.

## Layout

```
src/devicelab/
  cli.py          # argument parsing / entry point
  runner.py       # safe subprocess wrapper (no shell, timeouts)
  adb.py          # ADB device listing + properties
  fastboot.py     # Fastboot device listing + getvar
  firmware.py     # firmware archive inspection (zip, hashes, build.prop)
  diagnostics.py  # battery / storage / memory / uptime
  partitions.py   # partition information
  report.py       # automated Markdown / JSON reports
tests/            # unittest suite, mocked tool output
```

## Roadmap

- [x] CLI skeleton: doctor, adb, fastboot, partitions, diagnostics, firmware, report
- [ ] Live-device verification on a real test device
- [ ] Firmware: payload.bin / sparse image parsing
- [ ] Report: HTML output, multi-device reports
- [ ] Fastboot: guarded flashing commands behind explicit confirmation

## License

MIT
