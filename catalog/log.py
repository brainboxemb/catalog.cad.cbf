"""Keeps everything that is said to a CAD program, and what it answers.

Both programs work in the same way. CBF starts `mitcad-cli`, and the Python library of
SolidCraft starts `solidcraft-cli`. They send one JSON message per line, and get one
back. We let them start `catalog-log` instead. That starts the real program, and passes
every line on unchanged in both directions, while it keeps a copy with the time.

---
architecture: [ARCH-LOG-01]
"""

import contextlib
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

PROGRAM, FILE = "CATALOG_LOG_PROGRAM", "CATALOG_LOG_FILE"
SETTINGS = {"solidcraft": "SOLIDCRAFT_CLI", "mitcad": "CBF_MITCAD_CLI"}
"""The setting with which each program can be replaced by another one."""


@contextlib.contextmanager
def log_to(file: Path, program: str) -> Iterator[None]:
    """Keep everything that is said to a program that starts in this block."""
    file.parent.mkdir(parents=True, exist_ok=True)
    file.unlink(missing_ok=True)
    setting = SETTINGS[program]
    old = os.environ.get(setting)
    # `solidcraft` finds the program itself, and downloads it when that is needed.
    real = _installed("solidcraft") if program == "solidcraft" else old or "mitcad-cli"
    os.environ |= {
        PROGRAM: json.dumps({"command": real, "setting": setting, "old": old}),
        FILE: str(file),
        setting: _installed("catalog-log"),
    }
    try:
        yield
    finally:
        del os.environ[PROGRAM], os.environ[FILE], os.environ[setting]
        if old is not None:
            os.environ[setting] = old


def _installed(name: str) -> str:
    """Find a command that was installed beside this Python."""
    return shutil.which(name, path=Path(sys.executable).parent) or name


def main() -> int:
    """Stand between CBF and the real program."""
    real = json.loads(os.environ[PROGRAM])
    environment = {**os.environ}
    del environment[real["setting"]]
    if real["old"] is not None:
        environment[real["setting"]] = real["old"]
    process = subprocess.Popen(
        [real["command"], *sys.argv[1:]],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        env=environment,
    )
    lock = threading.Lock()
    with open(os.environ[FILE], "a", encoding="utf-8") as file:

        def pass_on(source: Any, target: Any, kind: str) -> None:
            for line in source:
                # First the log, so that a message that crashes the program is in it.
                text = line.decode("utf-8", "replace").rstrip()
                with lock:
                    file.write(json.dumps({"at": time.time(), kind: text}) + "\n")
                    file.flush()
                target.write(line)
                target.flush()
            target.close()

        # A daemon, so that we stop when the program does, also if CBF says nothing.
        arguments = (sys.stdin.buffer, process.stdin, "sent")
        threading.Thread(target=pass_on, args=arguments, daemon=True).start()
        pass_on(process.stdout, sys.stdout.buffer, "received")
        return process.wait()


if __name__ == "__main__":
    sys.exit(main())
