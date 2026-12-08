from __future__ import annotations

import hashlib
import zipfile
from pathlib import Path

CHUNK = 1024 * 1024


def _hashes(path: Path) -> dict:
    h = {"md5": hashlib.md5(), "sha256": hashlib.sha256()}
    with path.open("rb") as fh:
        while data := fh.read(CHUNK):
            for algo in h.values():
                algo.update(data)
    return {k: v.hexdigest() for k, v in h.items()}


def inspect(path_str: str) -> dict:
    path = Path(path_str)
    if not path.is_file():
        raise FileNotFoundError(path_str)
    info: dict = {
        "file": str(path), "size_bytes": path.stat().st_size,
        "hashes": _hashes(path), "is_zip": zipfile.is_zipfile(path),
        "entries": [], "build_prop": {},
    }
    if info["is_zip"]:
        with zipfile.ZipFile(path) as zf:
            info["entries"] = [
                {"name": i.filename, "size": i.file_size} for i in zf.infolist()
            ]
            for entry in info["entries"]:
                if entry["name"].endswith("build.prop"):
                    text = zf.read(entry["name"]).decode("utf-8", "replace")
                    info["build_prop"] = dict(
                        line.split("=", 1) for line in text.splitlines()
                        if "=" in line and not line.startswith("#")
                    )
    return info
