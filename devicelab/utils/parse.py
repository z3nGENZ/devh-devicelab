"""Small parsing helpers shared by modules."""
from __future__ import annotations


def parse_key_value(text: str, sep: str = ":") -> dict:
    result = {}
    for line in text.splitlines():
        if sep in line:
            key, _, value = line.partition(sep)
            result[key.strip()] = value.strip()
    return result


def parse_getprop(text: str) -> dict:
    result = {}
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("[") and "]:" in line:
            key, _, value = line[1:].partition("]:")
            result[key.strip()] = value.strip().strip("[]")
    return result
