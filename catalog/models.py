"""Finds the models, and reads the header in which each says what it is.

---
architecture: [ARCH-FOLDER-01]
"""

import ast
import re
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).parents[1]
_COMMIT = re.compile(r"lib\.py\.cad\.cbf/archive/([0-9a-f]{40})\.tar\.gz")


@dataclass(frozen=True)
class Model:
    """One folder in models/."""

    folder: Path
    summary: str
    """The text at the top of model.py."""
    header: dict[str, Any]
    """The YAML below it; see docs/architecture/model-folder.md for the fields."""

    @property
    def name(self) -> str:
        return self.folder.name

    @property
    def file(self) -> Path:
        return self.folder / "model.py"

    def expected(self, program: str) -> dict[str, Any]:
        """Return what we expect in one program; only the volume can differ."""
        expected = self.header["expected"]
        volume = expected["volume"]
        if isinstance(volume, dict):
            volume = volume[program]
        return {**expected, "volume": volume}


def find() -> list[Model]:
    """Return every model, by name."""
    return [read(file.parent) for file in sorted(ROOT.glob("models/*/model.py"))]


def read(folder: Path) -> Model:
    summary, header = read_header(folder / "model.py")
    return Model(folder, summary, header)


def read_header(file: Path) -> tuple[str, dict[str, Any]]:
    """Return the text and the YAML in the docstring of a Python file."""
    docstring = ast.get_docstring(ast.parse(file.read_text("utf-8"))) or ""
    text, _, header = docstring.partition("\n---\n")
    return text.strip(), yaml.safe_load(header) or {}


def cbf_commit() -> str:
    """Return the commit of CBF that this catalog uses.

    ---
    architecture: [ARCH-VERSION-01]
    """
    project = tomllib.loads((ROOT / "pyproject.toml").read_text("utf-8"))["project"]
    (commit,) = _COMMIT.findall(" ".join(project["dependencies"]))
    return commit
