"""Makes the output: the pages, sources, pictures, commands and STEP files.

It goes to the branch build/main, and not in the sources.

---
architecture: [ARCH-OUTPUT-01, ARCH-WORKSPACE-01]
"""

import shutil
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path
from typing import Any

import yaml

from catalog import measure
from catalog.measure import Result
from catalog.models import CATALOG, Model, Repository, cbf_commit, file_in
from catalog.programs import NAMES, PROGRAMS

CBF = "https://github.com/brainboxemb/lib.py.cad.cbf"
LISTS = {"waits_for_cbf": "Waits for CBF", "not_here_yet": "Not here yet"}
Results = dict[str, dict[str, Result]]
"""The result of every model in every program, by their names."""


def make(
    models: list[Model],
    build: Path,
    output: Path,
    commits: dict[str, str],
    repository: Repository = CATALOG,
) -> None:
    """Make the output from what was measured in every program.

    The first page names the commit of this repository, and of those that it uses.
    """
    shutil.rmtree(output, ignore_errors=True)
    results: Results = {}
    for model in models:
        target = output / model.name
        target.mkdir(parents=True)
        mine = results[model.name] = {}
        for program in PROGRAMS:
            source = build / model.name / program
            mine[program] = measure.read(source)
            for made, kept in {
                "picture.png": f"{program}.png",
                "commands.txt": f"{program}.txt",
                f"{model.name}.step": f"{program}.step",
            }.items():
                # A model that was refused has no picture.
                if (source / made).exists():
                    shutil.copyfile(source / made, target / kept)
        shutil.copyfile(model.file, target / model.file.name)
        _write(target / "measured.yml", _yaml(_measured(mine)))
        _write(target / "README.md", _page(model, mine, repository))
    snapshot = _snapshot(results, commits)
    _write(output / "snapshot.yml", _yaml(snapshot))
    _write(output / "README.md", _overview(models, results, snapshot, repository))


def _write(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")


def _yaml(data: dict[str, Any]) -> str:
    return yaml.safe_dump(data, sort_keys=False, default_flow_style=None)


def _measured(results: dict[str, Result]) -> dict[str, Any]:
    """Round, so that a new version only shows a difference that matters."""
    return {
        program: {"problem": result.problem}
        if result.problem
        else _rounded(result.measured)
        for program, result in results.items()
    }


def _rounded(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: _rounded(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_rounded(item) for item in value]
    return round(value, 3) + 0.0 if isinstance(value, float) else value


def _snapshot(results: Results, commits: dict[str, str]) -> dict[str, Any]:
    """Return when and with what this was made: the part that always changes."""
    seconds = {
        name: {program: round(result.seconds, 1) for program, result in mine.items()}
        for name, mine in results.items()
    }
    return {
        "made": datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC"),
        **commits,
        "cbf": cbf_commit(),
        "cbf_version": version("cbf"),
        "programs": {
            program: next(mine[program].version for mine in results.values())
            for program in PROGRAMS
        },
        "seconds": seconds,
    }


def _overview(
    models: list[Model],
    results: Results,
    snapshot: dict[str, Any],
    repository: Repository,
) -> str:
    commit, versions = snapshot["cbf"], snapshot["programs"]
    seconds = sum(sum(mine.values()) for mine in snapshot["seconds"].values())
    sources = " and ".join(
        f"[the {each.name}]({each.url}/tree/{snapshot[each.name]})"
        for each in repository.all
    )
    programs = " | ".join(f"{NAMES[p]} {versions[p]}" for p in PROGRAMS)
    lines = [
        f"# CBF {repository.name}: all models",
        "",
        f"Made on {snapshot['made']} from {sources} "
        f"with CBF [{snapshot['cbf_version']}]({CBF}/tree/{commit}). Building and "
        f"measuring took {seconds:.0f} seconds; see [snapshot.yml](snapshot.yml).",
        "",
        f"| Model | {programs} |",
        "| --- |" + " --- |" * len(PROGRAMS),
    ]
    for model in models:
        mine = results[model.name]
        pictures = " | ".join(
            "refused"
            if mine[p].problem
            else f'<img src="{model.name}/{p}.png" width="300" alt="{NAMES[p]}">'
            for p in PROGRAMS
        )
        summary = " ".join(model.summary.split())
        title = f"**[{model.title}]({model.name}/README.md)**"
        lines.append(f"| {title}<br>{summary} | {pictures} |")
    waiting = [
        f"- [{model.title}]({model.name}/README.md): {item}"
        for model in models
        for item in model.header.get("waits_for_cbf", [])
    ]
    if waiting:
        lines += ["", "## Waits for CBF", ""]
        lines += ["What the models now solve in another way, until CBF can do it.", ""]
        lines += waiting
    return "\n".join(lines) + "\n"


def _page(model: Model, results: dict[str, Result], repository: Repository) -> str:
    header = model.header
    source = f"[{model.file.name}]({model.file.name})"
    if used := _used(model, repository):
        source += f", which uses {', '.join(used)}"
    pictures = [
        "refused" if result.problem else f"![{NAMES[p]}]({p}.png)"
        for p, result in results.items()
    ]
    lines = [
        f"# {model.title}",
        "",
        model.summary,
        "",
        "| " + " | ".join(NAMES[p] for p in results) + " |",
        "|" + " --- |" * len(results),
        "| " + " | ".join(pictures) + " |",
        "",
        "| | Solids | Volume (mm³) | Size (mm) | Files |",
        "| --- | --- | --- | --- | --- |",
        *_expected(model),
        *(
            f"| {NAMES[p]} | refused: {result.problem} | | | [commands]({p}.txt) |"
            if result.problem
            else _row(
                NAMES[p], result.measured, f"[commands]({p}.txt), [STEP]({p}.step)"
            )
            for p, result in results.items()
        ),
        "",
        f"**Where the expected values come from.** {header['expected']['reason']}"
        if "expected" in header
        else "This model has no expected values yet.",
        "",
        f"- Model: {source}",
        *([f"- Design: {header['source']}"] if "source" in header else []),
        "- All models: [overview](../README.md)",
    ]
    for field, heading in LISTS.items():
        if items := header.get(field):
            lines += ["", f"## {heading}", "", *(f"- {item}" for item in items)]
    return "\n".join(lines) + "\n"


def _used(model: Model, repository: Repository) -> list[str]:
    """Return a link to the source of every model that this one imports."""
    links = []
    for name in sorted(model.imports):
        for each in repository.all:
            if file_in(each.models / name).is_file():
                here = each is repository
                start = ".." if here else f"{each.url}/blob/build/main"
                place = "" if here else f" from the {each.name}"
                links.append(f"[{name}.py]({start}/{name}/{name}.py){place}")
                break
    return links


def _expected(model: Model) -> list[str]:
    """Return one row, or a row per program when they make another volume."""
    if "expected" not in model.header:
        return []
    if not isinstance(model.header["expected"]["volume"], dict):
        return [_row("Expected", model.header["expected"], "")]
    return [_row(f"Expected in {NAMES[p]}", model.expected(p), "") for p in PROGRAMS]


def _row(name: str, solid: dict[str, Any], files: str) -> str:
    pairs = zip(solid["minimum"], solid["maximum"], strict=True)
    size = " x ".join(f"{round(high - low, 3):g}" for low, high in pairs)
    return f"| {name} | {solid['solids']} | {solid['volume']:,.3f} | {size} | {files} |"
