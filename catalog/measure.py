"""Builds models in a CAD program, and compares them with what we expect.

Uses CBF as every user can: only through its public functions.

---
architecture: [ARCH-FOLDER-01]
"""

from pathlib import Path
from typing import Any

from cbf.backends import MitCad, SolidCraft
from cbf.errors import CbfError
from cbf.forge import Forge

from catalog.models import Model

PROGRAMS = {"solidcraft": SolidCraft, "mitcad": MitCad}
LENGTH_LIMIT = 0.0001  # mm
VOLUME_LIMIT = 0.05  # mm3, unless the model gives another volume_limit


def run(program: str, models: list[Model], output: Path) -> dict[str, dict[str, Any]]:
    """Build the models in one session, and return what each measures.

    The picture and the design files go to a folder in output for each model. A model
    that the program refuses has a problem, and the next one goes on.
    """
    results = {}
    with Forge(PROGRAMS[program]()) as forge:
        for model in models:
            try:
                results[model.name] = _build(
                    forge, model, output / model.name / program
                )
            except CbfError as error:
                results[model.name] = {"problem": str(error)}
    return results


def _build(forge: Forge, model: Model, folder: Path) -> dict[str, Any]:
    folder.mkdir(parents=True, exist_ok=True)
    forge.build(forge.load_model(model.file))
    solids = forge.measure()
    (folder / "picture.png").write_bytes(forge.picture())
    forge.save(folder / f"{model.name}.step")
    if not solids:
        return {"problem": "nothing is left of the model"}
    return {
        "solids": len(solids),
        "volume": sum(solid.volume for solid in solids),
        "minimum": [min(solid.minimum[axis] for solid in solids) for axis in range(3)],
        "maximum": [max(solid.maximum[axis] for solid in solids) for axis in range(3)],
    }


def compare(model: Model, measured: dict[str, Any], slack: float = 0) -> list[str]:
    """Return every difference between a measurement and the header of the model.

    Slack is what the measurement may differ extra, because it was rounded.
    """
    if "problem" in measured:
        return [measured["problem"]]
    expected = model.header["expected"]
    problems = []
    if measured["solids"] != expected["solids"]:
        problems.append(f"{measured['solids']} solids, not {expected['solids']}")
    volume_limit = expected.get("volume_limit", VOLUME_LIMIT) + slack
    if abs(measured["volume"] - expected["volume"]) > volume_limit:
        problems.append(f"volume {measured['volume']}, not {expected['volume']} mm3")
    for corner in ("minimum", "maximum"):
        pairs = zip(measured[corner], expected[corner], strict=True)
        if any(abs(one - two) > LENGTH_LIMIT + slack for one, two in pairs):
            problems.append(f"{corner} {measured[corner]}, not {expected[corner]}")
    return problems
