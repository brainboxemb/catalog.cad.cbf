"""The command line: measure the models, make the output, and show what changed.

---
architecture: [ARCH-FOLDER-01, ARCH-OUTPUT-01]
"""

import argparse
import subprocess
import sys

from catalog import branch, changes, measure, pages
from catalog.measure import Result
from catalog.models import ROOT, Model, find
from catalog.programs import PROGRAMS

MEASURED = ROOT / "build" / "measured"
OUTPUT = ROOT / "build" / "output"


def main() -> int:
    parser = argparse.ArgumentParser(prog="python -m catalog")
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("measure", help="build, and compare with the header")
    check.add_argument("word", nargs="?", default="", help="part of a model name")
    check.add_argument("--cad", choices=[*PROGRAMS, "all"], default="all")
    commands.add_parser("output", help="make the pages from what was measured")
    commands.add_parser("changes", help="compare the output with build/main")
    asked = parser.parse_args()

    if asked.command == "output":
        head = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        )
        pages.make(find(), MEASURED, OUTPUT, head.strip())
        print(f"See {OUTPUT / 'README.md'}")
        return 0
    if asked.command == "changes":
        print(changes.describe(branch.read("main", ROOT), changes.read(OUTPUT)))
        return 0
    models = [model for model in find() if asked.word in model.name]
    if not models:
        print(f"No model has {asked.word!r} in its name.")
        return 1
    programs = list(PROGRAMS) if asked.cad == "all" else [asked.cad]
    # Build all of them, also after a failure.
    good = []
    for program in programs:
        results = measure.run(program, models, MEASURED)
        good += [_report(model, program, results[model.name]) for model in models]
    return 0 if all(good) else 1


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
