# Changelog

## 1.0.0 — 2026-12-08
- Security posture module: verified boot, bootloader lock, SELinux, encryption, security-patch age, root indicators, developer options
- Performance module: CPU cores / max frequency, RAM usage, uptime, load average
- Device health score (0–100) with a transparent, per-component breakdown — in CLI, reports and dashboard
- New CLI commands: `security`, `performance`, `health`, `monitor` (live), `screenshot`, `logcat --follow` (live streaming)
- Website rebuilt: premium minimal light UI, real-time Server-Sent Events stream, health-score ring, battery trend chart, security checklist, multi-device switcher
- Reports now include security, performance and health score; HTML report restyled to the same minimal theme

## 0.2.0 — 2026-12-08
- Restructure to the official Project 01 spec: Typer + Rich CLI, core/modules/reports layout
- Wireless ADB connect/disconnect, packages, partitions, logcat filtering, firmware inspection
- JSON and HTML diagnostic reports, live web dashboard (polling)
- GitHub Actions CI, Linux .deb / wheel / sdist release
