"""Checks what we can know of every model without a CAD program.

---
architecture: [ARCH-FOLDER-01, ARCH-VERSION-01]
"""

import pytest
from cbf.forge import Forge

from catalog.models import CATALOG, cbf_commit, find
from catalog.programs import PROGRAMS


@pytest.mark.parametrize("model", find(), ids=lambda model: model.name)
def test_the_model_can_be_sent_to_every_program(model):
    """Runs the file with the fixed version of CBF, and makes the commands for both
    programs. A function that CBF renamed or removed gives an error here, long before a
    CAD program starts.
    """
    tree = Forge(model_path=CATALOG.model_path).load_model(model.file)

    for backend in PROGRAMS.values():
        assert backend().translate(tree)


def test_cbf_is_one_fixed_commit():
    """Reads the version of CBF from pyproject.toml. It must be a full commit, because a
    branch such as main would change without a change here.
    """
    assert len(cbf_commit()) == 40
