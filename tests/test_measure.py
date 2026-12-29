"""Checks that a wrong measurement is seen, and that all models use one session.

The numbers are made up, and the CAD program only pretends.

---
architecture: [ARCH-FOLDER-01, ARCH-LOG-01]
"""

import json
import os
from pathlib import Path
from typing import ClassVar

import pytest
from cbf.backends import Command, Measurement, MitCad
from cbf.errors import BackendError

from catalog import measure
from catalog.measure import compare
from catalog.models import Model

CUBE = {"solids": 1, "volume": 1000.0, "minimum": [0, 0, 0], "maximum": [10, 10, 10]}
MODEL = Model(Path("cube"), "A cube.", {"expected": CUBE})


def test_a_very_small_difference_is_fine():
    """Gives a volume and a size that differ less than the limits, as the two CAD
    programs do from each other. That is no problem.
    """
    measured = {**CUBE, "volume": 1000.01, "maximum": [10.00001, 10, 10]}

    assert compare(MODEL, measured) == []


@pytest.mark.parametrize(
    ("change", "word"),
    [
        ({"solids": 2}, "solids"),
        ({"volume": 1000.1}, "volume"),
        ({"minimum": [0, 0, -0.001]}, "minimum"),
        ({"maximum": [10.001, 10, 10]}, "maximum"),
    ],
)
def test_a_real_difference_is_named(change, word):
    """Changes one value at a time by more than its limit. Exactly that value must be
    reported, so that you know where to look.
    """
    (problem,) = compare(MODEL, {**CUBE, **change})

    assert word in problem


def test_a_model_can_have_its_own_volume_limit():
    """Gives a volume that is 0.08 mm3 off. That is too much for most models, but
    fine for a model that allows 0.1 mm3 in its header.
    """
    measured = {**CUBE, "volume": 1000.08}
    wider = Model(Path("cube"), "A cube.", {"expected": {**CUBE, "volume_limit": 0.1}})

    assert compare(MODEL, measured)
    assert compare(wider, measured) == []


class Pretend(MitCad):
    """Keeps what happened. A box of 2 is refused, and a box of 3 stops the program."""

    happened: ClassVar[list[str]] = []

    def translate(self, node):
        return [Command("box", {"length": node.length})]

    def start(self):
        self.happened.append("start")
        self.running = True
        Path(os.environ["CATALOG_LOG_FILE"]).touch()

    def stop(self):
        self.happened.append("stop")

    def clear(self):
        if not self.running:
            raise BackendError("not running")

    def send(self, commands):
        self.length = commands[0].params["length"]
        self.happened.append(f"box {self.length:g}")
        question = {"id": 1, "method": f"box {self.length:g}"}
        with open(os.environ["CATALOG_LOG_FILE"], "a", encoding="utf-8") as log:
            log.write(json.dumps({"sent": json.dumps(question)}) + "\n")
        if self.length == 2:
            raise BackendError("no")
        if self.length == 3:
            self.running = False
            raise OSError("the program is gone")

    def measure(self):
        return [Measurement(self.length, (0, 0, 0), (1, 1, 1))]

    def picture(self):
        return b"PNG"

    def save(self, path):
        path.write_text("STEP", "utf-8")


def test_all_models_use_one_session_and_a_failure_does_not_stop_them(
    tmp_path, monkeypatch
):
    """Builds five boxes. The second is refused, and the fourth crashes the program. The
    program may only start again after the crash, the other boxes must be measured, and
    each has only its own commands.
    """
    monkeypatch.setitem(measure.PROGRAMS, "mitcad", Pretend)
    monkeypatch.setattr(Pretend, "happened", [])
    models = []
    for number, length in enumerate([1, 2, 4, 3, 5]):
        folder = tmp_path / f"box{number}"
        folder.mkdir()
        text = f"from cbf import Box\n\nmodel = Box({length}, 1, 1)\n"
        (folder / "model.py").write_text(text, "utf-8")
        models.append(Model(folder, "A box.", {}))

    results = measure.run("mitcad", models, tmp_path / "measured")

    assert Pretend.happened == [
        *("start", "box 1", "box 2", "box 4", "box 3"),
        *("stop", "start", "box 5", "stop"),
    ]
    problems = [result.problem for result in results.values()]
    assert problems == ["", "no", "", "the program is gone", ""]
    assert results["box4"].measured["volume"] == 5
    said = (tmp_path / "measured" / "box2" / "mitcad" / "commands.txt").read_text()
    assert "> box 4 {}" in said
    assert "box 2" not in said
