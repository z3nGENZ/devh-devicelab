from __future__ import annotations

from .adb import shell


def storage(serial: str) -> dict:
    df = shell(serial, "df", "/data")
    lines = df.splitlines()
    data_partition = {}
    if len(lines) >= 2:
        parts = lines[1].split()
        if len(parts) >= 6:
            data_partition = {"filesystem": parts[0], "size": parts[1], "used": parts[2],
                              "available": parts[3], "use_percent": parts[4], "mount": parts[5]}
    return {"data_partition": data_partition, "df_raw": df}
