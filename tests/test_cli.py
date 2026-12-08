import unittest
from unittest.mock import patch

from devicelab import adb, fastboot, firmware
from devicelab.runner import Result


def fake_run(stdout="", stderr=""):
    return lambda argv, timeout=30: Result(argv, 0, stdout, stderr)


class AdbTests(unittest.TestCase):
    def test_devices_parsing(self):
        with patch("devicelab.adb.run", fake_run("List of devices attached\nemulator-5554\tdevice\nabc123\tunauthorized\n")):
            devs = adb.devices()
        self.assertEqual(devs[0], {"serial": "emulator-5554", "state": "device"})
        self.assertEqual(devs[1]["state"], "unauthorized")


class FastbootTests(unittest.TestCase):
    def test_devices_from_stderr(self):
        with patch("devicelab.fastboot.run", fake_run("", "XYZ123\tfastboot\n")):
            self.assertEqual(fastboot.devices()[0]["serial"], "XYZ123")


class FirmwareTests(unittest.TestCase):
    def test_inspect_zip_with_build_prop(self):
        import io, tempfile, zipfile, os
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr("system/build.prop", "ro.product.model=Pixel\nro.build.id=ABC1\n")
            zf.writestr("boot.img", b"\x00" * 16)
        with tempfile.NamedTemporaryFile("wb", suffix=".zip", delete=False) as fh:
            fh.write(buf.getvalue()); path = fh.name
        try:
            info = firmware.inspect(path)
        finally:
            os.unlink(path)
        self.assertTrue(info["is_zip"])
        self.assertEqual(info["build_prop"]["ro.product.model"], "Pixel")
        self.assertIn("sha256", info["hashes"])


if __name__ == "__main__":
    unittest.main()
