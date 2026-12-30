"""Finds the models, and reads the header in which each says what it is.

---
architecture: [ARCH-FOLDER-01, ARCH-WORKSPACE-01]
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
class Repository:
    """A repository with models: the catalog, or the workspace that uses it.

    ---
    architecture: [ARCH-WORKSPACE-01]
    """

    name: str
    root: Path
    url: str
    uses: "Repository | None" = None
    """Another repository, with models that the models here can import too."""

    @property
    def models(self) -> Path:
        return self.root / "models"

    @property
    def all(self) -> "list[Repository]":
        """This repository, and those that it uses."""
        return [self, *(self.uses.all if self.uses else [])]

    @property
    def model_path(self) -> list[Path]:
        """Where models can import each other from; see ARCH-FOLDER-01."""
        return [repository.models for repository in self.all]


CATALOG = Repository("catalog", ROOT, "https://github.com/brainboxemb/catalog.cad.cbf")


@dataclass(frozen=True)
class Model:
    """One folder in models/."""

    folder: Path
    summary: str
    """The text at the top of the file."""
    header: dict[str, Any]
    """The YAML below it; see docs/architecture/model-folder.md for the fields."""

    @property
    def name(self) -> str:
        return self.folder.name

    @property
    def file(self) -> Path:
        return file_in(self.folder)

    @property
    def title(self) -> str:
        return self.header.get("title", self.name)

    @property
    def imports(self) -> set[str]:
        """Everything that this file imports, also what is no model."""
        imported = set()
        for node in ast.walk(_parse(self.file)):
            if isinstance(node, ast.Import):
                imported |= {alias.name for alias in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module)
        return imported

    def expected(self, program: str) -> dict[str, Any]:
        """Return what we expect in one program; only the volume can differ."""
        expected = self.header["expected"]
        volume = expected["volume"]
        if isinstance(volume, dict):
            volume = volume[program]
        return {**expected, "volume": volume}


def find(repository: Repository = CATALOG) -> list[Model]:
    """Return every model, by name."""
    folders = sorted(repository.models.iterdir())
    return [read(folder) for folder in folders if file_in(folder).is_file()]


def file_in(folder: Path) -> Path:
    """Return the file of a model. It has the name of its folder."""
    return folder / f"{folder.name}.py"


def read(folder: Path) -> Model:
    summary, header = read_header(file_in(folder))
    return Model(folder, summary, header)


def read_header(file: Path) -> tuple[str, dict[str, Any]]:
    """Return the text and the YAML in the docstring of a Python file."""
    docstring = ast.get_docstring(_parse(file)) or ""
    text, _, header = docstring.partition("\n---\n")
    return text.strip(), yaml.safe_load(header) or {}


def _parse(file: Path) -> ast.Module:
    """Read a file. One with a typing error counts as empty: building it says why."""
    try:
        return ast.parse(file.read_text("utf-8"))
    except SyntaxError:
        return ast.Module([], [])


def cbf_commit() -> str:
    """Return the commit of CBF that this catalog uses.

    ---
    architecture: [ARCH-VERSION-01]
    """
    project = tomllib.loads((ROOT / "pyproject.toml").read_text("utf-8"))["project"]
    (commit,) = _COMMIT.findall(" ".join(project["dependencies"]))
    return commit
