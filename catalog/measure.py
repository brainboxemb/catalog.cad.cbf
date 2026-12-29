"""Builds models in a CAD program, and compares them with what we expect.

Uses CBF as every user can: only through its public functions.

---
architecture: [ARCH-FOLDER-01, ARCH-LOG-01]
"""

import json
import shutil
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from cbf.errors import CbfError
from cbf.forge import Forge

from catalog import commands
from catalog.log import log_to
from catalog.models import Model
from catalog.programs import PROGRAMS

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


def run(program: str, model: Model, folder: Path) -> Result:
    """Build a model in a session of its own, and return what came out of it.

    When the program refuses the model, the result has a problem, and the logs show
    what was said until then.
    """
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    result = Result()
    log = folder / "log.jsonl"
    start = time.monotonic()
    try:
        with log_to(log, program), Forge(PROGRAMS[program]()) as forge:
            result.measured = _build(forge, model, folder)
    except CbfError as error:
        result.problem = str(error)
    result.seconds = time.monotonic() - start
    if log.exists():
        text, result.version = commands.read(log)
        (folder / "commands.txt").write_text(text, encoding="utf-8")
    (folder / RESULT).write_text(json.dumps(asdict(result), indent=1), encoding="utf-8")
    return result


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


def compare(model: Model, measured: dict[str, Any]) -> list[str]:
    """Return every difference between a measurement and the header of the model."""
    expected = model.header["expected"]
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
