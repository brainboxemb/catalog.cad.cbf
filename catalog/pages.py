"""Writes what we measured, and the pages that show it on GitHub.

---
architecture: [ARCH-FOLDER-01, ARCH-VERSION-01]
"""

import shutil
from pathlib import Path
from typing import Any

import yaml

from catalog.models import ROOT, Model, cbf_commit, find

NAMES = {"solidcraft": "SolidCraft", "mitcad": "MitCAD"}
CBF = "https://github.com/brainboxemb/lib.py.cad.cbf"
LISTS = {"waits_for_cbf": "Waits for CBF", "not_here_yet": "Not here yet"}
MADE = "<!-- Made by `python -m catalog update`; change model.py instead. -->"


def keep(model: Model, results: dict[str, dict[str, Any]], build: Path) -> None:
    """Write the measurements and pictures of one model in its folder.

    Rounded, so that a new version of CBF only shows a difference that matters.
    """
    record = {
        "cbf": cbf_commit(),
        "programs": {name: rounded(result) for name, result in results.items()},
    }
    text = yaml.safe_dump(record, sort_keys=False, default_flow_style=None)
    model.record.write_text(text, encoding="utf-8")
    for program in results:
        picture = build / model.name / program / "picture.png"
        shutil.copyfile(picture, model.folder / f"{program}.png")


def rounded(value: Any) -> Any:
    """Return the same data, with every number rounded to 0.001."""
    if isinstance(value, dict):
        return {key: rounded(item) for key, item in value.items()}
    if isinstance(value, list):
        return [rounded(item) for item in value]
    return round(value, 3) + 0.0 if isinstance(value, float) else value


def write() -> None:
    """Write the page of every model, and the overview."""
    for path, text in texts().items():
        path.write_text(text, encoding="utf-8")


def texts() -> dict[Path, str]:
    """Return what every page must contain."""
    models = find()
    pages = {model.folder / "README.md": _page(model) for model in models}
    return {**pages, ROOT / "models" / "README.md": _overview(models)}


def _page(model: Model) -> str:
    header = model.header
    record = yaml.safe_load(model.record.read_text("utf-8"))
    programs = record["programs"]
    expected = header["expected"]
    rows = [("Expected", expected), *((NAMES[p], programs[p]) for p in programs)]
    lines = [
        MADE,
        f"# {header['title']}",
        "",
        model.summary,
        "",
        "| " + " | ".join(NAMES[p] for p in programs) + " |",
        "| " + " | ".join("---" for _ in programs) + " |",
        "| " + " | ".join(f"![{NAMES[p]}]({p}.png)" for p in programs) + " |",
        "",
        "| | Solids | Volume (mm³) | Size (mm) |",
        "| --- | --- | --- | --- |",
        *(_row(name, solid) for name, solid in rows),
        "",
        f"**Where the expected values come from.** {expected['reason']}",
        "",
        f"- Model: [model.py](model.py)\n- Design: {header['source']}",
        f"- Measured with CBF [`{record['cbf'][:7]}`]({CBF}/tree/{record['cbf']})",
    ]
    for field, heading in LISTS.items():
        if items := header.get(field):
            lines += ["", f"## {heading}", "", *(f"- {item}" for item in items)]
    return "\n".join(lines) + "\n"


def _row(name: str, solid: dict[str, Any]) -> str:
    pairs = zip(solid["minimum"], solid["maximum"], strict=True)
    size = " x ".join(f"{round(high - low, 3):g}" for low, high in pairs)
    return f"| {name} | {solid['solids']} | {solid['volume']:,.3f} | {size} |"


def _overview(models: list[Model]) -> str:
    lines = [MADE, "# Models", "", "| | Model | |", "| --- | --- | --- |"]
    for model in models:
        picture = f'<img src="{model.name}/solidcraft.png" width="200" alt="">'
        title = f"[{model.header['title']}]({model.name}/)"
        summary = " ".join(model.summary.split())
        lines.append(f"| {picture} | {title} | {summary} |")
    lines += ["", "## Waits for CBF", ""]
    lines += ["What we now solve in another way, until CBF can do it.", ""]
    for model in models:
        name = f"[{model.header['title']}]({model.name}/)"
        items = model.header.get("waits_for_cbf", [])
        lines += [f"- {name}: {item}" for item in items]
    return "\n".join(lines) + "\n"
