"""Says what changed between two outputs, for the summary of a pull request.

---
architecture: [ARCH-OUTPUT-01]
"""

import difflib
from pathlib import Path

import yaml

from catalog.programs import NAMES

MAX_LINES = 60
Files = dict[str, bytes]


def read(folder: Path) -> Files:
    return {
        path.relative_to(folder).as_posix(): path.read_bytes()
        for path in sorted(folder.rglob("*"))
        if path.is_file()
    }


def describe(old: Files, new: Files) -> str:
    """Return the differences as Markdown.

    The snapshot, the first page and the STEP files are left out: they hold a time or a
    commit, so they differ every time. The pull request itself shows a changed source.
    """
    if not old:
        return "There is no earlier output on `build/main` to compare with.\n"
    lines = ["## Compared with `build/main`", "", *_versions(old, new)]
    before, after = _models(old), _models(new)
    for name in sorted(before | after):
        if name not in after:
            lines += [f"- **{name}**: removed"]
        elif name not in before:
            lines += [f"- **{name}**: new"]
        else:
            lines += _model(name, old, new) or [f"- {name}: no difference"]
    return "\n".join(lines) + "\n"


def _models(files: Files) -> set[str]:
    return {path.split("/")[0] for path in files if "/" in path}


def _versions(old: Files, new: Files) -> list[str]:
    one, two = (yaml.safe_load(files["snapshot.yml"]) for files in (old, new))
    # An older output has only the commit.
    pairs = [
        ("CBF", *(made.get("cbf_version", made["cbf"][:7]) for made in (one, two)))
    ]
    pairs += [
        (NAMES[program], one["programs"].get(program), version)
        for program, version in two["programs"].items()
    ]
    changed = [f"- {name}: {a} → {b}" for name, a, b in pairs if a != b]
    return [*changed, ""] if changed else []


def _model(name: str, old: Files, new: Files) -> list[str]:
    lines = []
    for program, title in NAMES.items():
        picture = f"{name}/{program}.png"
        if old.get(picture) != new.get(picture):
            lines.append(f"- **{name}** in {title}: the picture changed")
    for file, what in [
        ("measured.yml", "the measurements"),
        *(
            (f"{program}.txt", f"the commands for {NAMES[program]}")
            for program in NAMES
        ),
    ]:
        path = f"{name}/{file}"
        one, two = (files.get(path, b"").decode().splitlines() for files in (old, new))
        if one != two:
            lines += [f"- **{name}**: {what} changed", "", *_difference(one, two), ""]
    return lines


def _difference(one: list[str], two: list[str]) -> list[str]:
    changed = list(difflib.unified_diff(one, two, lineterm="", n=0))[2:]
    shown = changed[:MAX_LINES]
    if len(changed) > MAX_LINES:
        shown.append(f"... {len(changed) - MAX_LINES} more lines")
    # Four backticks, because an answer of a program can have three.
    return [
        "<details><summary>Show</summary>",
        "",
        "````diff",
        *shown,
        "````",
        "",
        "</details>",
    ]
