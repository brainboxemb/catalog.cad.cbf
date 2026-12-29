"""The command line: measure the models, or write their pages again.

---
architecture: [ARCH-FOLDER-01, ARCH-VERSION-01]
"""

import argparse
import sys
from pathlib import Path

from catalog import measure, pages
from catalog.models import ROOT, find

BUILD = ROOT / "build"


def main() -> int:
    parser = argparse.ArgumentParser(prog="python -m catalog")
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser(
        "measure", help="build, and compare with what we expect"
    )
    check.add_argument("--cad", choices=[*measure.PROGRAMS, "all"], default="all")
    update = commands.add_parser("update", help="measure, and write the pages again")
    for command in (check, update):
        command.add_argument("word", nargs="?", default="", help="part of a model name")
    asked = parser.parse_args()

    models = [model for model in find() if asked.word in model.name]
    if not models:
        print(f"No model has {asked.word!r} in its name.")
        return 1
    cad = getattr(asked, "cad", "all")
    programs = list(measure.PROGRAMS) if cad == "all" else [cad]
    results = {program: measure.run(program, models, BUILD) for program in programs}

    problems = []
    for program, measured in results.items():
        for model in models:
            found = measure.compare(model, measured[model.name])
            print(f"{model.name} in {program}: {'FAILED' if found else 'ok'}")
            problems += [f"{model.name} in {program}: {text}" for text in found]
    if problems:
        print("\n".join(problems))
        return 1
    if asked.command == "update":
        for model in models:
            pages.keep(model, {p: results[p][model.name] for p in programs}, BUILD)
        pages.write()
        print(f"Wrote {Path('models').as_posix()}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
