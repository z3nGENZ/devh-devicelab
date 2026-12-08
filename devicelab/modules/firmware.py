"""Firmware archive inspection (extra module beyond the core spec)."""
from __future__ import annotations

import hashlib
import zipfile
from pathlib import Path

CHUNK = 1024 * 1024


def inspect(path_str: str) -> dict:
    path = Path(path_str)
    if not path.is_file():
        raise FileNotFoundError(path_str)
    hashes = {"md5": hashlib.md5(), "sha256": hashlib.sha256()}
    with path.open("rb") as fh:
        while data := fh.read(CHUNK):
            for h in hashes.values():
                h.update(data)
    info = {"file": str(path), "size_bytes": path.stat().st_size,
            "hashes": {k: v.hexdigest() for k, v in hashes.items()},
            "is_zip": zipfile.is_zipfile(path), "entries": [], "build_prop": {}}
    if info["is_zip"]:
        with zipfile.ZipFile(path) as zf:
            info["entries"] = [{"name": i.filename, "size": i.file_size} for i in zf.infolist()]
            for entry in info["entries"]:
                if entry["name"].endswith("build.prop"):
                    text = zf.read(entry["name"]).decode("utf-8", "replace")
                    info["build_prop"] = dict(l.split("=", 1) for l in text.splitlines()
                                              if "=" in l and not l.startswith("#"))
    return info
