"""Builds models in a CAD program, and compares them with what we expect.

Uses CBF as every user can: only through its public functions.

---
architecture: [ARCH-FOLDER-01, ARCH-LOG-01]
"""

import contextlib
import json
import shutil
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from cbf.backends import Backend, Message
from cbf.errors import CbfError
from cbf.forge import Forge

from catalog import commands
from catalog.models import CATALOG, Model, Repository
from catalog.programs import PROGRAMS, version

LENGTH_LIMIT = 0.0001  # mm
VOLUME_LIMIT = 0.05  # mm3, unless the model gives another volume_limit
RESULT = "result.json"


@dataclass
class Result:
    """What one program made of one model."""

    measured: dict[str, Any] = field(default_factory=dict)
    problem: str = ""
    seconds: float = 0
    version: str = ""
    """The version of the program."""


def run(
    program: str, models: list[Model], folder: Path, repository: Repository = CATALOG
) -> dict[str, Result]:
    """Build the models in one session, and return what came out of each.

    A model that fails does not stop the others. Its result has a problem, and its
    commands show what was said until then.
    """
    messages: list[Message] = []
    backend = PROGRAMS[program](on_message=messages.append)
    made_with = version(program)
    results = {}
    with Forge(backend, model_path=repository.model_path) as forge:
        for model in models:
            target = folder / model.name / program
            shutil.rmtree(target, ignore_errors=True)
            target.mkdir(parents=True)
            result = results[model.name] = Result(version=made_with)
            messages.clear()
            start = time.monotonic()
            try:
                result.measured = _build(forge, model, target)
            except Exception as error:  # A program can fail in any way; go on.
                result.problem = str(error) or type(error).__name__
            result.seconds = time.monotonic() - start
            for name, write in (
                ("commands.txt", commands.write),
                ("log.jsonl", commands.write_all),
            ):
                (target / name).write_text(write(messages), encoding="utf-8")
            text = json.dumps(asdict(result), indent=1)
            (target / RESULT).write_text(text, encoding="utf-8")
            if result.problem:
                _recover(backend)
    return results


def _recover(backend: Backend) -> None:
    """Start the program again when it does not answer after a failure."""
    try:
        backend.clear()
    except Exception:  # It may have crashed, so nothing it says is certain.
        with contextlib.suppress(Exception):
            backend.stop()
        backend.start()


def read(folder: Path) -> Result:
    """Return a result that was measured before, perhaps on another machine."""
    return Result(**json.loads((folder / RESULT).read_text("utf-8")))


def _build(forge: Forge, model: Model, folder: Path) -> dict[str, Any]:
    forge.build(forge.load_model(model.file))
    solids = forge.measure()
    if not solids:
        raise CbfError("Nothing is left of the model.")
    (folder / "picture.png").write_bytes(forge.picture())
    forge.save(folder / f"{model.name}.step")
    return {
        "solids": len(solids),
        "volume": sum(solid.volume for solid in solids),
        "minimum": [min(solid.minimum[axis] for solid in solids) for axis in range(3)],
        "maximum": [max(solid.maximum[axis] for solid in solids) for axis in range(3)],
    }


def compare(model: Model, program: str, measured: dict[str, Any]) -> list[str]:
    """Return every difference between a measurement and the header of the model.

    Without expected values it only has to build. The tests of the catalog refuse that.
    """
    if "expected" not in model.header:
        return []
    expected = model.expected(program)
    problems = []
    if measured["solids"] != expected["solids"]:
        problems.append(f"{measured['solids']} solids, not {expected['solids']}")
    volume_limit = expected.get("volume_limit", VOLUME_LIMIT)
    if abs(measured["volume"] - expected["volume"]) > volume_limit:
        problems.append(f"volume {measured['volume']}, not {expected['volume']} mm3")
    for corner in ("minimum", "maximum"):
        pairs = zip(measured[corner], expected[corner], strict=True)
        if any(abs(one - two) > LENGTH_LIMIT for one, two in pairs):
            problems.append(f"{corner} {measured[corner]}, not {expected[corner]}")
    return problems
