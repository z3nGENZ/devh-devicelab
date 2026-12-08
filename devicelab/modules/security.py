"""Security posture inspection: verified boot, SELinux, encryption, patch level."""
from __future__ import annotations

from datetime import date

from .adb import getprop, shell


def _setting(serial: str, namespace: str, key: str) -> str:
    try:
        return shell(serial, "settings", "get", namespace, key)
    except Exception:
        return ""


def security(serial: str) -> dict:
    selinux = ""
    try:
        selinux = shell(serial, "getenforce")
    except Exception:
        pass
    su_found = ""
    try:
        su_found = shell(serial, "sh", "-c", "command -v su || ls /system/bin/su /system/xbin/su /sbin/su 2>/dev/null | head -1")
    except Exception:
        pass
    patch = getprop(serial, "ro.build.version.security_patch")
    patch_age_days = None
    try:
        y, m, d = (int(x) for x in patch.split("-"))
        patch_age_days = (date.today() - date(y, m, d)).days
    except Exception:
        pass
    return {
        "verified_boot_state": getprop(serial, "ro.boot.verifiedbootstate"),
        "bootloader_locked": getprop(serial, "ro.boot.flash.locked"),
        "selinux": selinux,
        "encryption_state": getprop(serial, "ro.crypto.state"),
        "encryption_type": getprop(serial, "ro.crypto.type"),
        "security_patch": patch,
        "security_patch_age_days": patch_age_days,
        "usb_debugging_enabled": _setting(serial, "global", "adb_enabled") == "1",
        "developer_options_enabled": _setting(serial, "global", "development_settings_enabled") == "1",
        "root_indicators": bool(su_found.strip()),
    }
