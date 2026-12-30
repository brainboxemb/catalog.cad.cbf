"""The command line: measure the models, make the output, and show what changed.

---
architecture: [ARCH-FOLDER-01, ARCH-OUTPUT-01, ARCH-WORKSPACE-01]
"""

import argparse
import subprocess
import sys

from catalog import branch, changes, measure, pages
from catalog.measure import Result
from catalog.models import CATALOG, Model, Repository, find
from catalog.programs import PROGRAMS


def main(repository: Repository = CATALOG, prog: str = "python -m catalog") -> int:
    """Do what the command line asks, for the models of one repository."""
    build = repository.root / "build"
    measured, output = build / "measured", build / "output"
    parser = argparse.ArgumentParser(prog=prog)
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("measure", help="build, and compare with the header")
    check.add_argument("word", nargs="?", default="", help="part of a model name")
    check.add_argument("--cad", choices=[*PROGRAMS, "all"], default="all")
    commands.add_parser("output", help="make the pages from what was measured")
    commands.add_parser("changes", help="compare the output with build/main")
    asked = parser.parse_args()

    if asked.command == "output":
        commits = {each.name: _commit(each) for each in repository.all}
        pages.make(find(repository), measured, output, commits, repository)
        print(f"See {output / 'README.md'}")
        return 0
    if asked.command == "changes":
        print(
            changes.describe(branch.read("main", repository.root), changes.read(output))
        )
        return 0
    models = [model for model in find(repository) if asked.word in model.name]
    if not models:
        print(f"No model has {asked.word!r} in its name.")
        return 1
    programs = list(PROGRAMS) if asked.cad == "all" else [asked.cad]
    # Build all of them, also after a failure.
    good = []
    for program in programs:
        results = measure.run(program, models, measured, repository)
        good += [_report(model, program, results[model.name]) for model in models]
    return 0 if all(good) else 1


def _commit(repository: Repository) -> str:
    command = ["git", "rev-parse", "HEAD"]
    return subprocess.check_output(command, cwd=repository.root, text=True).strip()


def _report(model: Model, program: str, result: Result) -> bool:
    problems = [result.problem] if result.problem else []
    problems = problems or measure.compare(model, program, result.measured)
    word = "FAILED" if problems else "ok"
    print(f"{model.name} in {program}: {word} ({result.seconds:.1f} s)")
    for problem in problems:
        print(f"  {problem}")
    return not problems


if __name__ == "__main__":
    sys.exit(main())
