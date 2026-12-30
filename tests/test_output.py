"""Checks the output with made-up results, and the output branch in a small repository.

---
architecture: [ARCH-OUTPUT-01]
"""

import json
import subprocess
from dataclasses import asdict

import pytest

from catalog import branch, changes, pages
from catalog.measure import RESULT, Result
from catalog.models import Model
from catalog.programs import PROGRAMS

CUBE = {"solids": 1, "volume": 1000.0, "minimum": [0, 0, 0], "maximum": [10, 10, 10]}
SOURCE = "from math import sqrt\n\nimport ball\n"


@pytest.fixture
def make(tmp_path):
    """Make the output of one cube, and return its files."""

    def run(volume=1000.0, commands="> box {}\n", problem="", expects=1000.0):
        expected = {**CUBE, "volume": expects, "reason": "Calculated."}
        header = {"title": "Cube", "source": "none", "expected": expected}
        for name, text in {"ball": "import cbf\n", "cube": SOURCE}.items():
            (tmp_path / name).mkdir(exist_ok=True)
            (tmp_path / name / f"{name}.py").write_text(text, "utf-8")
        model = Model(tmp_path / "cube", "A cube.", header)
        for program in PROGRAMS:
            folder = tmp_path / "measured" / "cube" / program
            folder.mkdir(parents=True, exist_ok=True)
            result = Result({**CUBE, "volume": volume}, problem, 1.5, "1.2.3")
            (folder / RESULT).write_text(json.dumps(asdict(result)), "utf-8")
            (folder / "commands.txt").write_text(commands, "utf-8")
            (folder / "picture.png").write_bytes(b"PNG")
        pages.make([model], tmp_path / "measured", tmp_path / "output", "abc")
        return changes.read(tmp_path / "output")

    return run


def git(folder, *arguments):
    command = ["git", "-C", str(folder), *arguments]
    return subprocess.run(
        command, check=True, stdout=subprocess.PIPE, text=True
    ).stdout.strip()


@pytest.fixture
def repository(tmp_path):
    """A repository with an empty origin."""
    folder = tmp_path / "repository"
    subprocess.run(["git", "init", "-q", "--bare", tmp_path / "origin"], check=True)
    subprocess.run(["git", "init", "-q", folder], check=True)
    git(folder, "remote", "add", "origin", str(tmp_path / "origin"))
    return folder


def test_a_page_shows_what_we_expect_in_each_program(make):
    """Expects another volume in each program. The page must show both, by name."""
    page = make(expects={"solidcraft": 990.0, "mitcad": 1000.0})["cube/README.md"]

    assert "| Expected in SolidCraft | 1 | 990.000 |" in page.decode()
    assert "| Expected in MitCAD | 1 | 1,000.000 |" in page.decode()


def test_the_source_is_beside_the_page(make):
    """Makes the output of a cube that imports a ball. The source of the cube must be in
    its folder, and the page must link to it and to the source of the ball. It must not
    name what is no model, such as math.
    """
    files = make()

    assert files["cube/cube.py"].decode() == SOURCE
    line = "- Model: [cube.py](cube.py), which uses [ball.py](../ball/ball.py)\n"
    assert line in files["cube/README.md"].decode()


def test_the_overview_shows_every_model_and_with_what_it_was_made(make):
    """Makes the output of one model. The first page must have its pictures, and the
    versions, because that is what you see first on the branch.
    """
    page = make()["README.md"].decode()

    assert "[Cube](cube/README.md)" in page
    assert 'src="cube/solidcraft.png"' in page
    assert 'src="cube/mitcad.png"' in page
    assert "MitCAD 1.2.3" in page


def test_a_refused_model_is_shown_as_refused(make):
    """Makes the output of a model that the programs refused. The page must say so with
    the reason, instead of leaving the model out.
    """
    page = make(problem="no such edge")["cube/README.md"].decode()

    assert "refused: no such edge" in page


def test_equal_outputs_have_no_differences(make):
    """Compares two outputs of the same model. Only the time can differ, and that must
    not be called a change.
    """
    assert "cube: no difference" in changes.describe(make(), make())


def test_a_difference_is_shown_with_its_lines(make):
    """Changes the volume and a command. The summary must show the old and the new line
    of both.
    """
    text = changes.describe(make(), make(volume=900.0, commands="> box {2}\n"))

    assert "the measurements changed" in text
    assert "the commands for SolidCraft changed" in text
    assert "-> box {}" in text
    assert "+> box {2}" in text


def test_new_and_removed_models_are_named(make):
    """Compares with an output that has another model, in both directions."""
    old = make()
    new = {path.replace("cube/", "ball/"): data for path, data in old.items()}
    text = changes.describe(old, new)

    assert "**ball**: new" in text
    assert "**cube**: removed" in text


def test_an_output_branch_is_replaced_and_has_no_history(make, repository, tmp_path):
    """Writes an output branch twice. It must have only the second output, in one
    commit, so that the repository does not grow. The sources stay as they are.
    """
    make()
    (tmp_path / "output" / "old.txt").write_text("old", "utf-8")
    branch.write(tmp_path / "output", "main", repository)
    files = make(volume=900.0)
    branch.write(tmp_path / "output", "main", repository)

    assert branch.read("main", repository) == files
    count = git(tmp_path / "origin", "rev-list", "--count", "build/main")
    assert count == "1"
    assert git(repository, "status", "--porcelain") == ""


def test_there_can_be_no_output_yet(repository):
    """Asks for a branch that does not exist, as the first time. That is no error, and
    the summary says that there is nothing to compare with.
    """
    old = branch.read("main", repository)

    assert old == {}
    assert "no earlier output" in changes.describe(old, {})


@pytest.mark.parametrize("target", ["", "../main", "pr-0", "gh-pages"])
def test_only_output_branches_are_written(make, repository, tmp_path, target):
    """Tries to write to a name that is no output branch. That must be refused, because
    writing replaces everything on the branch.
    """
    make()

    with pytest.raises(ValueError, match="Give main or pr-N"):
        branch.write(tmp_path / "output", target, repository)
