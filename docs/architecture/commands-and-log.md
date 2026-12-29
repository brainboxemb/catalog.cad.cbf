---
id: ARCH-LOG-01
title: We keep every command with its answer, the same in every run
status: accepted
proven_by: [tests/test_log.py, tests/test_measure.py]
---

# We keep every command with its answer, the same in every run

**Problem.** When a volume or a picture changes, or a program refuses a model, you want to
see what was sent to the CAD program and what it answered. But times and temporary folders
differ for each run, and would hide the real differences.

**Choice.** Everything that is said is kept. From that we make a text to read and compare.

| | Commands with answers | Complete log |
| --- | --- | --- |
| File | `<program>.txt` in [the output](output.md) | `build/measured/<name>/<program>/log.jsonl` |
| Good for | reading, and seeing what changed | finding out the last detail |
| Times, temporary folders, document numbers | left out | yes |
| Numbers | rounded to 0.000001 | as sent |
| Long answers | cut off after 600 characters, with a code that changes when the rest does | complete |
| Making the picture and the STEP file | left out | yes, without the picture itself |
| On GitHub | on the output branch | under Artifacts of every check |

In the text, `>` is a command that builds something, and `<` is the answer. A question starts
with `?` and is indented, so you can skip it:

```
> solid.cylinder {...}
< {...}

    ? body_topology {...}
    < {...}
```

CBF asks such a question to find the edges that the author chose, for example. It changes
nothing in the model.

**Where it comes from.** CBF itself lets us read along: we give the backend a function with
`on_message`, and it gets every message with its answer, also when the program refuses it or
stops. CBF also says whether a message builds or only asks. The catalog only writes it down.

Each program starts once, and builds all models in that session. A model that fails does not
stop the others, and after a crash the program starts again, as in the `runner` of CBF. The
text of a model has only its own part of the session, so a new model does not change the
text of the others.

## How we talk to the programs

| | SolidCraft | MitCAD |
| --- | --- | --- |
| CBF uses | the Python library `solidcraft`, installed with pip | its own small connection, because MitCAD has no Python library |
| that starts | `solidcraft-cli mcp` | `mitcad-cli mcp` |
| the messages | MCP: one JSON message per line | the same |
