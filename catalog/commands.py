"""Makes a log easy to read, and the same in every run.

---
architecture: [ARCH-LOG-01]
"""

import hashlib
import json
import re
from typing import Any

LONGEST = 600
NOT_STEADY = {"ms", "timing_ms", "document"}
"""Times, and the number of the document: that depends on the models before it."""
NOT_THE_MODEL = {"initialize", "screenshot", "model_render", "model_export"}
NOT_THE_MODEL |= {"file.export_step"}
"""Messages that make no part of the model: hello, the picture and the files."""
ASKS = re.compile(r"model_query|body_topology|measure|(inspect|select|selection)\..*")
"""What only asks the program something. Anything else is shown as building."""
EXPLAINED = "# > builds something    ? only asks something    < is the answer"
_OWN_FOLDER = re.compile(r"[^\"\s]*cbf-(?:solidcraft|mitcad)-[^/\\\"]+[/\\]*")


def version(log: str) -> str:
    """Return the version of the program, from its answer to the first hello."""
    for entry in map(json.loads, log.splitlines()):
        answer = _message(entry.get("received", "")).get("result", {})
        if "serverInfo" in answer:
            return answer["serverInfo"]["version"]
    return ""


def read(log: str) -> str:
    """Return the commands with their answers, from the part of a log for one model."""
    lines, names, space = [EXPLAINED], {}, ""
    for entry in map(json.loads, log.splitlines()):
        message = _message(entry.get("sent") or entry.get("received"))
        number = message.get("id")
        if number is None:
            continue
        if "sent" in entry:
            names[number], content, asks = _command(message)
            if names[number] not in NOT_THE_MODEL:
                # Questions are indented, so that you see at once what builds.
                space, sign = ("    ", "?") if asks else ("", ">")
                lines += ["", f"{space}{sign} {names[number]} {_text(content)}"]
            continue
        # An answer to a question of an earlier model has no name here.
        if names.get(number, "initialize") not in NOT_THE_MODEL:
            answer = message.get("result") or message.get("error") or {}
            failed = "error" in message or answer.get("isError")
            # The same answer is also in "content", as text.
            content = _shorten(_text(answer.get("structuredContent") or answer))
            lines.append(f"{space}< {'ERROR ' if failed else ''}{content}")
    return "\n".join(lines) + "\n"


def _message(line: str) -> dict[str, Any]:
    try:
        message = json.loads(line)
    except ValueError:
        return {}
    return message if isinstance(message, dict) else {}


def _command(message: dict[str, Any]) -> tuple[str, Any, bool]:
    """Take the command out of its envelope, and say whether it only asks something."""
    if message["method"] != "tools/call":
        return message["method"], message.get("params", {}), False
    tool, content = message["params"]["name"], message["params"]["arguments"]
    match tool, content:
        case "call_command", {"id": name, "params": params}:
            return name, params, bool(ASKS.fullmatch(name))
        case "model_command", {"command": [{"cmd": name, **params}]}:
            return name, params, False
        case "model_query", {"query": {"query": name, **params}}:
            return name, params, True
    return tool, content, bool(ASKS.fullmatch(tool))


def _text(content: Any) -> str:
    text = json.dumps(_steady(content), ensure_ascii=False)
    return _OWN_FOLDER.sub("", text)


def _steady(value: Any) -> Any:
    """Leave out what differs for each run, and round away the noise."""
    if isinstance(value, dict):
        return {
            key: _steady(item) for key, item in value.items() if key not in NOT_STEADY
        }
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
