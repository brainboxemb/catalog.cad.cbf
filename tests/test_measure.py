"""Checks that a wrong measurement is really seen, with made-up numbers.

---
architecture: [ARCH-FOLDER-01]
"""

from pathlib import Path

import pytest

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


def test_a_refused_model_gives_the_reason():
    """Gives the result of a model that the CAD program refused. The message of the
    program must come through, and nothing is compared.
    """
    assert compare(MODEL, {"problem": "no such edge"}) == ["no such edge"]
