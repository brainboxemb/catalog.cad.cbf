"""Checks the log with a program that only pretends to be a CAD program.

---
architecture: [ARCH-LOG-01]
"""

import json
import os
import subprocess
import sys

import pytest

from catalog import commands
from catalog.log import log_to

PRETEND = """
import json, sys
print("arguments", *sys.argv[1:], flush=True)
for line in sys.stdin:
    number = json.loads(line)["id"]
    if number == 2:
        answer = {"id": number, "error": {"message": "no such edge"}}
    else:
        answer = {"id": number, "result": {"structuredContent": {"volume": 8}}}
    print(json.dumps(answer), flush=True)
sys.exit(3)
"""


@pytest.fixture
def program(tmp_path):
    """A small program that answers every message, and refuses the second one."""
    file = tmp_path / "pretend"
    file.write_text(f"#!{sys.executable}\n{PRETEND}", encoding="utf-8")
    file.chmod(0o755)
    return str(file)


def call(number, name, **arguments):
    params = {"name": name, "arguments": arguments}
    return {"id": number, "method": "tools/call", "params": params}


def log(*messages):
    """Write a log of pairs: who said it, and what."""
    return "\n".join(
        json.dumps({"at": 1.5, who: json.dumps(what)}) for who, what in messages
    )


@pytest.mark.skipif(os.name == "nt", reason="Windows cannot start the pretend program")
def test_everything_is_passed_on_and_kept(tmp_path, monkeypatch, program):
    """Talks to the pretend program through the log, as CBF does. The answers, the
    arguments and the exit code must be the same as without the log, and the log has
    every message, also the refusal.
    """
    monkeypatch.setenv("CBF_MITCAD_CLI", program)
    messages = [call(1, "make", size=2), call(2, "round")]
    asked = "".join(json.dumps(message) + "\n" for message in messages)

    def talk():
        started = [os.environ["CBF_MITCAD_CLI"], "mcp", "--flag"]
        done = subprocess.run(started, input=asked, stdout=subprocess.PIPE, text=True)
        return done.stdout, done.returncode

    file = tmp_path / "log.jsonl"
    with log_to(file, "mitcad"):
        with_log = talk()

    assert with_log == talk()
    text = commands.read(file.read_text("utf-8"))
    assert '> make {"size": 2}' in text
    assert '< {"volume": 8}' in text
    assert '< ERROR {"message": "no such edge"}' in text


@pytest.mark.parametrize("old", [None, "my-mitcad"])
def test_the_settings_are_put_back(tmp_path, monkeypatch, old):
    """Uses the log once, with an error inside. After it the program of the user must be
    chosen again, or every later session would be logged too.
    """
    if old:
        monkeypatch.setenv("CBF_MITCAD_CLI", old)
    else:
        monkeypatch.delenv("CBF_MITCAD_CLI", raising=False)
    before = dict(os.environ)

    with pytest.raises(ValueError), log_to(tmp_path / "log.jsonl", "mitcad"):
        assert os.environ["CBF_MITCAD_CLI"] != old
        raise ValueError

    assert dict(os.environ) == before


def test_the_commands_are_the_same_in_every_run():
    """Reads two logs of the same work, with another time, folder and document, and
    noise in the last digits. The text must be equal, or every run would seem a change.
    """

    def once(ms, folder, noise):
        path = f"/tmp/cbf-mitcad-{folder}/part.step"
        answer = {"ms": ms, "document": folder, "path": path, "volume": 8 + noise}
        return commands.read(
            log(
                ("sent", call(1, "save", path=path)),
                ("received", {"id": 1, "result": {"structuredContent": answer}}),
            )
        )

    assert once(1.2, "abc", 1e-12) == once(3.4, "xyz", -1e-12)


def test_a_long_answer_is_cut_but_a_change_in_it_shows():
    """Reads two very long answers that differ only at the end. Both are cut off, and
    the code behind them must still differ.
    """

    def once(last):
        answer = {"edges": [*range(5000), last]}
        return commands.read(
            log(
                ("sent", call(1, "edges")),
                ("received", {"id": 1, "result": {"structuredContent": answer}}),
            )
        )

    assert len(once(1)) < 1000
    assert once(1) != once(2)


def test_the_envelope_is_left_out():
    """Reads a command as each program wants it wrapped. Both must show only the name of
    the command and its values, and the hello gives the version of the program.
    """
    server = {"serverInfo": {"version": "1.2.3"}}
    said = log(
        ("sent", {"id": 1, "method": "initialize", "params": {}}),
        ("received", {"id": 1, "result": server}),
        ("sent", call(2, "call_command", id="solid.box", params={"height": 2})),
        (
            "sent",
            call(3, "model_command", document="D", command=[{"cmd": "a", "b": 1}]),
        ),
    )

    text = commands.read(said)
    assert '\n> solid.box {"height": 2}\n' in text
    assert '\n> a {"b": 1}\n' in text
    assert commands.version(said) == "1.2.3"


def test_a_question_looks_different_from_a_command():
    """Reads a command between two questions, one for each program. The questions and
    their answers must be indented with their own sign, and the order must stay.
    """
    query = {"query": "edges", "body": "B1"}
    answer = {"result": {"structuredContent": {}}}
    text = commands.read(
        log(
            ("sent", call(1, "call_command", id="inspect.faces", params={})),
            ("received", {"id": 1, **answer}),
            ("sent", call(2, "call_command", id="solid.box", params={})),
            ("received", {"id": 2, **answer}),
            ("sent", call(3, "model_query", query=query)),
            ("received", {"id": 3, **answer}),
        )
    )

    signs = [line.split(" {")[0] for line in text.splitlines()[1:] if line]
    assert signs == [
        *("    ? inspect.faces", "    <"),
        *("> solid.box", "<"),
        *("    ? edges", "    <"),
    ]
