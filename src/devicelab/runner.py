"""Single place for all external tool calls.

No shell, explicit timeouts, captured output. Missing tools raise
ToolNotFound instead of crashing callers.
"""
from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass


class ToolNotFound(RuntimeError):
    pass


@dataclass
class Result:
    argv: list[str]
    returncode: int
    stdout: str
    stderr: str

    @property
    def ok(self) -> bool:
        return self.returncode == 0


def which(tool: str) -> str | None:
    return shutil.which(tool)


def run(argv: list[str], timeout: int = 30) -> Result:
    if not argv:
        raise ValueError("empty argv")
    if which(argv[0]) is None:
        raise ToolNotFound(f"{argv[0]} not found on PATH")
    proc = subprocess.run(
        argv, capture_output=True, text=True, timeout=timeout, shell=False
    )
    return Result(argv, proc.returncode, proc.stdout, proc.stderr)
