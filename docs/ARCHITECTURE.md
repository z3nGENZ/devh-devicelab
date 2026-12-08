# Architecture

Linux CLI (Typer + Rich) → DeviceLab Core (`core/device_manager.py`,
`core/command_runner.py`, common schema in `core/schema.py`) → modules
(ADB, Fastboot, hardware, battery, storage, logcat, packages, partitions,
firmware) → Android device over USB or wireless ADB. Reports
(`reports/json_report.py`, `reports/html_report.py`) are built from one
collected dataset (`reports/collect.py`).

All external calls go through `command_runner.run`: no shell, argument
lists only, timeouts, and a single `ToolNotFound` error for missing tools.
