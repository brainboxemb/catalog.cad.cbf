"""The CAD programs that this catalog uses.

---
architecture: [ARCH-FOLDER-01]
"""

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from cbf.backends import MitCad, SolidCraft

PROGRAMS = {"solidcraft": SolidCraft, "mitcad": MitCad}
NAMES = {"solidcraft": "SolidCraft", "mitcad": "MitCAD"}


def version(program: str) -> str:
    """Ask a program for its version."""
    if program == "solidcraft":
        # The Python library installs this command, and downloads the program.
        command = shutil.which("solidcraft", path=Path(sys.executable).parent)
    else:
        command = os.environ.get("CBF_MITCAD_CLI", "mitcad-cli")
    answer = subprocess.run(
        [command, "--version"], check=True, stdout=subprocess.PIPE, text=True
    )
    return re.search(r"\d+(\.\d+)+", answer.stdout).group()
