from unittest.mock import patch

from devicelab.core.scoring import health_score
from devicelab.modules import performance, security


def test_health_score_perfect_device():
    battery = {"level_percent": 90, "health": "2"}
    storage = {"data_partition": {"use_percent": "40%"}}
    sec = {"verified_boot_state": "green", "selinux": "Enforcing",
           "encryption_state": "encrypted", "security_patch_age_days": 30}
    result = health_score(battery, storage, sec)
    assert result["score"] == 100
    assert result["grade"] == "Excellent"


def test_health_score_penalizes_risks():
    battery = {"level_percent": 8, "health": "4"}
    storage = {"data_partition": {"use_percent": "97%"}}
    sec = {"verified_boot_state": "orange", "selinux": "Permissive",
           "encryption_state": "", "security_patch_age_days": 900}
    result = health_score(battery, storage, sec)
    assert result["score"] < 40
    assert result["grade"] == "Needs attention"


def test_security_parsing():
    props = {
        "ro.boot.verifiedbootstate": "green",
        "ro.boot.flash.locked": "1",
        "ro.crypto.state": "encrypted",
        "ro.crypto.type": "file",
        "ro.build.version.security_patch": "2999-01-05",
    }
    def fake_shell(s, *a, **k):
        if a and a[0] == "getenforce":
            return "Enforcing"
        if a and a[0] == "sh":
            return ""
        return "0"
    with patch("devicelab.modules.security.getprop", lambda s, p: props.get(p, "")), \
         patch("devicelab.modules.security.shell", fake_shell):
        data = security.security("serial")
    assert data["verified_boot_state"] == "green"
    assert data["selinux"] == "Enforcing"
    assert data["encryption_state"] == "encrypted"
    assert data["security_patch_age_days"] is not None and data["security_patch_age_days"] < 0
    assert data["root_indicators"] is False


def test_performance_parsing():
    meminfo = "MemTotal:       16384000 kB\nMemAvailable:    8192000 kB\nSwapTotal:       4194304 kB\n"
    cpuinfo = "processor\t: 0\nprocessor\t: 1\n"
    def fake_shell(serial, *args, **kwargs):
        joined = " ".join(args)
        if "meminfo" in joined:
            return meminfo
        if "cpuinfo" in joined and "cpufreq" not in joined:
            return cpuinfo
        if "uptime" in joined:
            return "3661.0 20000.0"
        if "loadavg" in joined:
            return "1.00 0.50 0.25 1/100 123"
        return ""
    with patch("devicelab.modules.performance.shell", fake_shell), \
         patch("devicelab.modules.performance.getprop", lambda s, p: "platform-x"):
        data = performance.performance("serial")
    assert data["cpu_cores"] == 2
    assert data["ram_used_percent"] == 50.0
    assert data["uptime_seconds"] == 3661
