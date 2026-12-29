"""Makes the commands of a model easy to read, and the same in every run.

---
architecture: [ARCH-LOG-01]
"""

import hashlib
import json
import re
from collections.abc import Iterable
from typing import Any

from cbf.backends import Message

LONGEST = 600
NOT_STEADY = {"ms", "timing_ms", "document", "document_id"}
"""Times, and the document: its number depends on the models before it, its id on the run."""
NOT_THE_MODEL = {"screenshot", "model_render", "model_export", "file.export_step"}
"""Messages that make no part of the model: the picture and the files."""
EXPLAINED = "# > builds something    ? only asks something    < is the answer"
_OWN_FOLDER = re.compile(r"[^\"\s]*cbf-(?:solidcraft|mitcad)-[^/\\\"]+[/\\]*")


def write(messages: Iterable[Message]) -> str:
    """Return a text with every command and its answer, in order."""
    lines = [EXPLAINED]
    for message in messages:
        if message.name in NOT_THE_MODEL:
            continue
        # Questions are indented, so that you see at once what builds.
        space, sign = ("", ">") if message.builds else ("    ", "?")
        lines += ["", f"{space}{sign} {message.name} {_text(message.params)}"]
        answer = f"ERROR {message.error}" if message.error else _text(message.answer)
        lines.append(f"{space}< {_shorten(answer)}")
    return "\n".join(lines) + "\n"


def write_all(messages: Iterable[Message]) -> str:
    """Return everything that was said, with one message per line."""
    # A picture is only named, not written out.
    lines = [json.dumps(vars(m), default=lambda x: type(x).__name__) for m in messages]
    return "".join(f"{line}\n" for line in lines)


def _text(content: Any) -> str:
    text = json.dumps(_steady(content), ensure_ascii=False, default=str)
    return _OWN_FOLDER.sub("", text)


def _steady(value: Any) -> Any:
    """Leave out what differs for each run, and round away the noise."""
    if isinstance(value, dict):
        kept = {key: item for key, item in value.items() if key not in NOT_STEADY}
        return {key: _steady(item) for key, item in kept.items()}
    if isinstance(value, list | tuple):
        return [_steady(item) for item in value]
    return round(value, 6) + 0.0 if isinstance(value, float) else value


def _shorten(text: str) -> str:
    """Cut off a long answer. The code still shows that something changed in it."""
    if len(text) <= LONGEST:
        return text
    code = hashlib.sha256(text.encode()).hexdigest()[:8]
    return f"{text[:LONGEST]}... ({len(text)} characters, code {code})"
