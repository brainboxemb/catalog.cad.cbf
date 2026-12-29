"""Checks that every Python file says what it is for, and refers to pages that exist.

---
architecture: [ARCH-FOLDER-01]
"""

import re

import pytest

from catalog.models import ROOT, find, read_header
from catalog.programs import PROGRAMS

FILES = sorted(
    path for part in ("catalog", "tests") for path in ROOT.glob(f"{part}/*.py")
)
PAGES = {
    re.search(r"^id: (\S+)$", page.read_text("utf-8"), re.M)[1]
    for page in ROOT.glob("docs/architecture/*.md")
}


@pytest.mark.parametrize("file", FILES, ids=lambda file: file.name)
def test_a_file_explains_itself(file):
    """Reads the docstring of a file. It needs a text, and a reference to a page in
    docs/architecture/ that really exists.
    """
    text, header = read_header(file)

    assert text
    assert header["architecture"]
    assert set(header["architecture"]) <= PAGES


@pytest.mark.parametrize("model", find(), ids=lambda model: model.name)
def test_a_model_has_a_complete_header(model):
    """Checks that a model has the text and the fields that its page needs, and nothing
    unknown, so that a typing error is seen.
    """
    needed = {"title", "source", "expected"}

    assert model.summary
    assert needed <= model.header.keys() <= needed | {"waits_for_cbf", "not_here_yet"}
    assert model.header["expected"].keys() - {"volume_limit"} == {
        "solids",
        "volume",
        "minimum",
        "maximum",
        "reason",
    }
    volume = model.header["expected"]["volume"]
    assert not isinstance(volume, dict) or volume.keys() == PROGRAMS.keys()
