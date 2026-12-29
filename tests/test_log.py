"""Checks the text with the commands, with made-up messages.

---
architecture: [ARCH-LOG-01]
"""

import json

from cbf.backends import Message

from catalog import commands


def test_the_commands_are_the_same_in_every_run():
    """Writes the same work twice, with another time, folder and document, and noise in
    the last digits. The text must be equal, or every run would seem a change.
    """

    def once(ms, folder, noise):
        path = f"/tmp/cbf-mitcad-{folder}/part.step"
        answer = {"ms": ms, "document": folder, "document_id": f"{folder}-2"}
        answer |= {"path": path, "volume": 8 + noise}
        return commands.write([Message("save", {"path": path}, answer, None, True)])

    assert once(1.2, "abc", 1e-12) == once(3.4, "xyz", -1e-12)


def test_a_long_answer_is_cut_but_a_change_in_it_shows():
    """Writes two very long answers that differ only at the end. Both are cut off, and
    the code behind them must still differ. The complete log has all of it.
    """

    def once(last):
        answer = {"edges": [*range(5000), last]}
        return [Message("edges", {}, answer, None, False)]

    assert len(commands.write(once(1))) < 1000
    assert commands.write(once(1)) != commands.write(once(2))
    complete = json.loads(commands.write_all(once(1)))
    assert complete["answer"] == once(1)[0].answer


def test_a_question_looks_different_from_a_command():
    """Writes a command between two questions, and a refusal. The questions and their
    answers must be indented with their own sign, the order must stay, and the picture
    is left out, because it is no part of the model.
    """
    text = commands.write(
        [
            Message("faces", {}, {}, None, False),
            Message("box", {"height": 2}, {}, None, True),
            Message("edges", {}, {}, None, False),
            Message("screenshot", {}, b"PNG", None, False),
            Message("round", {}, None, "no such edge", True),
        ]
    )

    assert text.splitlines()[1:] == [
        *("", "    ? faces {}", "    < {}"),
        *("", '> box {"height": 2}', "< {}"),
        *("", "    ? edges {}", "    < {}"),
        *("", "> round {}", "< ERROR no such edge"),
    ]
