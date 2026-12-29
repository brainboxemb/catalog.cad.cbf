---
id: ARCH-LOG-01
title: We keep every command with its answer, the same in every run
status: accepted
proven_by: [tests/test_log.py]
---

# We keep every command with its answer, the same in every run

**Problem.** When a volume or a picture changes, or a program refuses a model, you want to
see what was sent to the CAD program and what it answered. But times and temporary folders
differ for each run, and would hide the real differences.

**Choice.** Everything that is said is kept. From that we make a text to read and compare.

| | Commands with answers | Raw log |
| --- | --- | --- |
| File | `<program>.txt` in [the output](output.md) | `build/measured/<name>/<program>/log.jsonl` |
| Good for | reading, and seeing what changed | finding out the last detail |
| Times, temporary folders | left out | yes |
| Numbers | rounded to 0.000001 | as sent |
| Long answers | cut off after 600 characters, with a code that changes when the rest does | complete |
| Making the picture and the STEP file | left out | yes |
| On GitHub | on the output branch | under Artifacts of every check |

In the text, `>` is a command and `<` is its answer. Between the commands are also
questions, such as `body_topology`: CBF asks which edges there are, to find the ones that the
author chose.

## How we talk to the programs

| | SolidCraft | MitCAD |
| --- | --- | --- |
| CBF uses | the Python library `solidcraft`, installed with pip | its own small connection, because MitCAD has no Python library |
| that starts | `solidcraft-cli mcp` | `mitcad-cli mcp` |
| the messages | MCP: one JSON message per line | the same |

So both can be logged in the same place: between the library and the command line program.
Both can be told to start another program, with the settings `SOLIDCRAFT_CLI` and
`CBF_MITCAD_CLI`. We let them start `catalog-log` (`catalog/log.py`), which passes everything
on unchanged. CBF and the library do not know about it, so the log is what really was said.
