from unittest.mock import patch

from devicelab.core import device_manager
from devicelab.core.command_runner import Result
from devicelab.modules import battery, logcat
from devicelab.reports import html_report, json_report


def fake(stdout="", stderr=""):
    return lambda argv, timeout=30: Result(argv, 0, stdout, stderr)


def test_list_devices_wireless_and_usb():
    out = "List of devices attached\nemulator-5554 device model:Pixel_8\n192.168.1.5:5555 device\n"
    with patch("devicelab.core.device_manager.run", fake(out)):
        devs = device_manager.list_devices()
    assert devs[0].transport == "usb" and devs[0].model == "Pixel 8"
    assert devs[1].transport == "wireless"


def test_battery_parsing():
    raw = "level: 82\nstatus: 2\nhealth: 2\ntemperature: 293\nvoltage: 4210\ntechnology: Li-ion\n"
    with patch("devicelab.modules.battery.shell", lambda *a, **k: raw):
        data = battery.battery("serial")
    assert data["level_percent"] == 82
    assert data["temperature_c"] == 29.3


def test_logcat_filter():
    text = "I/App( 100): info line\nE/App( 100): error line\nD/App( 100): debug line\n"
    kept = logcat.filter_logcat(text, "error")
    assert kept == ["E/App( 100): error line"]


def test_reports_render():
    data = {"device": {"model": "Pixel <8>"}}
    assert '"Pixel <8>"' in json_report.render(data)
    page = html_report.render(data)
    assert "Pixel &lt;8&gt;" in page and page.startswith("<!DOCTYPE html>")
