"""Makes a log easy to read, and the same in every run.

---
architecture: [ARCH-LOG-01]
"""

import hashlib
import json
import re
from pathlib import Path
from typing import Any

LONGEST = 600
TIMES = {"ms", "timing_ms"}
NOT_THE_MODEL = {"initialize", "screenshot", "model_render", "model_export"}
NOT_THE_MODEL |= {"file.export_step"}
"""Messages that make no part of the model: hello, the picture and the files."""
_OWN_FOLDER = re.compile(r"[^\"\s]*cbf-(?:solidcraft|mitcad)-[^/\\\"]+[/\\]*")


def read(log: Path) -> tuple[str, str]:
    """Return the commands with their answers, and the version of the program."""
    lines, names, version = [], {}, ""
    for entry in map(json.loads, log.read_text("utf-8").splitlines()):
        message = _message(entry.get("sent") or entry.get("received"))
        number = message.get("id")
        if number is None:
            continue
        if "sent" in entry:
            names[number], content = _command(message)
            if names[number] not in NOT_THE_MODEL:
                lines += ["", f"> {names[number]} {_text(content)}"]
            continue
        answer = message.get("result") or message.get("error") or {}
        if names[number] == "initialize":
            version = answer["serverInfo"]["version"]
        elif names[number] not in NOT_THE_MODEL:
            failed = "error" in message or answer.get("isError")
            # The same answer is also in "content", as text.
            content = _shorten(_text(answer.get("structuredContent") or answer))
            lines.append(f"< {'ERROR ' if failed else ''}{content}")
    return "\n".join(lines[1:]) + "\n", version


def _message(line: str) -> dict[str, Any]:
    try:
        message = json.loads(line)
    except ValueError:
        return {}
    return message if isinstance(message, dict) else {}


def _command(message: dict[str, Any]) -> tuple[str, Any]:
    """Take the command out of the envelope that a program wants around it."""
    if message["method"] != "tools/call":
        return message["method"], message.get("params", {})
    tool, content = message["params"]["name"], message["params"]["arguments"]
    match tool, content:
        case "call_command", {"id": name, "params": params}:
            return name, params
        case "model_command", {"command": [{"cmd": name, **params}]}:
            return name, params
        case "model_query", {"query": {"query": name, **params}}:
            return name, params
    return tool, content


def _text(content: Any) -> str:
    text = json.dumps(_steady(content), ensure_ascii=False)
    return _OWN_FOLDER.sub("", text)


def _steady(value: Any) -> Any:
    """Leave out what differs for each run, and round away the noise."""
    if isinstance(value, dict):
        return {key: _steady(item) for key, item in value.items() if key not in TIMES}
    if isinstance(value, list):
        return [_steady(item) for item in value]
    return round(value, 6) + 0.0 if isinstance(value, float) else value


def _shorten(text: str) -> str:
    """Cut off a long answer. The code still shows that something changed in it."""
    if len(text) <= LONGEST:
        return text
    return f"{text[:LONGEST]}... ({len(text)} characters, code {_code(text)})"


def _code(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:8]
