# DEVH DeviceLab

[![CI](https://github.com/z3nGENZ/devh-devicelab/actions/workflows/ci.yml/badge.svg)](https://github.com/z3nGENZ/devh-devicelab/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/z3nGENZ/devh-devicelab)](https://github.com/z3nGENZ/devh-devicelab/releases)

**Live dashboard:** [http://rex:8080](http://rex:8080) (on the tailnet) · **Website:** https://toolkit.team-nocturnal.com

Professional Android device diagnostics and management platform for Linux.
Project 01 — toolkit.team-nocturnal.com

One CLI instead of dozens of manual ADB commands: connect a phone, run one
command, get a complete diagnostic report.

## Install

```bash
git clone https://github.com/z3nGENZ/devh-devicelab.git
cd devh-devicelab
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
devicelab --help
```

Requirements: Linux, Python 3.10+, Android platform-tools (`adb`, `fastboot`).

## Usage

```bash
devicelab devices                       # auto-detect USB / wireless devices
devicelab connect 192.168.1.20:5555     # wireless ADB
devicelab inspect                       # full device information
devicelab hardware                      # CPU / memory
devicelab battery                       # battery health
devicelab storage                       # storage usage
devicelab packages                      # installed packages (--third-party for user apps)
devicelab logcat --level error          # filtered logcat (verbose|debug|info|warning|error|fatal)
devicelab partitions                    # partition metadata (where permitted)
devicelab fastboot                      # bootloader + verified boot info
devicelab firmware inspect fw.zip       # firmware archive inspection
devicelab report --format json          # or --format html, --output report.html
```

Use `--serial <serial>` when more than one device is attached.

## Website (live dashboard)

```bash
devicelab-web --port 8080
# open http://<this-machine>:8080  (on the tailnet: http://rex:8080)
```

The dashboard is backed by the real toolkit modules: connected devices,
device information, battery, hardware, storage and error logcat refresh
every 3 seconds, and complete JSON/HTML reports can be downloaded.
Intended public home: https://toolkit.team-nocturnal.com

## Architecture

Linux CLI → DeviceLab Core (device manager + command runner) → ADB Manager,
Fastboot Inspector, Device Information, Logcat Analyzer → Android device,
with JSON / HTML reports out.

## Layout

See `docs/ARCHITECTURE.md`.

## Safety

Read-only by default. No flashing, wiping or unlocking commands.

## License

MIT
