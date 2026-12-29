"""Checks what we can know of every model without a CAD program.

---
architecture: [ARCH-FOLDER-01, ARCH-VERSION-01]
"""

import pytest
import yaml
from cbf.forge import Forge

from catalog import measure, pages
from catalog.models import cbf_commit, find

every_model = pytest.mark.parametrize("model", find(), ids=lambda model: model.name)


@every_model
def test_the_model_loads(model):
    """Runs model.py with the fixed version of CBF. A function that CBF renamed or
    removed gives an error here, long before a CAD program starts.
    """
    assert Forge().load_model(model.file)


@every_model
def test_the_record_belongs_to_this_version_of_cbf(model):
    """Reads which commit of CBF made the record. It must be the one in pyproject.toml,
    so nobody can raise the version without measuring again.
    """
    record = yaml.safe_load(model.record.read_text("utf-8"))

    assert record["cbf"] == cbf_commit(), "run: python -m catalog update"


@every_model
@pytest.mark.parametrize("program", measure.PROGRAMS)
def test_the_record_is_what_we_expect(model, program):
    """Compares the record of each program with the values in the header of the model,
    so the page never shows a measurement that is wrong or missing.
    """
    record = yaml.safe_load(model.record.read_text("utf-8"))

    expected = pages.rounded(model.header["expected"])
    del expected["reason"]

    for key, value in expected.items():
        # The record is rounded to 0.001, so the last digit may differ.
        assert record["programs"][program][key] == pytest.approx(value, abs=0.0011)


def test_the_pages_are_up_to_date():
    """Makes every page again in memory and compares it with the file. A change in a
    header that did not reach the page fails here.
    """
    old = [
        path.parent.name
        for path, text in pages.texts().items()
        if not path.exists() or path.read_text("utf-8") != text
    ]

    assert not old, "run: python -m catalog update"
