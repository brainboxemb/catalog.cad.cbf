---
id: ARCH-OUTPUT-01
title: What is made goes to an output branch without a history
status: accepted
proven_by: [tests/test_output.py]
---

# What is made goes to an output branch without a history

**Problem.** Pictures and measurements change with every new version. In `main` every old
picture would stay in the history, so the repository would keep growing. You also could not
see which files are written by hand.

**Choice.** `main` has only what people write. What is made from it goes to a branch of its
own, which is replaced as a whole and always has one commit.

| Branch | Written | From |
| --- | --- | --- |
| [`build/main`](https://github.com/brainboxemb/catalog.cad.cbf/tree/build/main) | after every merge | `main` |
| `build/pr-N` | only when you ask for it | pull request N |

What is on an output branch:

| File | What it is |
| --- | --- |
| `README.md` | all models with their pictures, and with what it was made |
| `snapshot.yml` | when it was made, with which versions, and how many seconds each model took |
| `<name>/README.md` | the page of one model |
| `<name>/<name>.py` | a copy of the source, so that you see it beside what it makes |
| `<name>/measured.yml` | what both programs measured |
| `<name>/solidcraft.png`, `mitcad.png` | the pictures |
| `<name>/solidcraft.txt`, `mitcad.txt` | [the commands with the answers](commands-and-log.md) |
| `<name>/solidcraft.step`, `mitcad.step` | the shape, for any CAD program |

**What changed in a pull request.** GitHub cannot show this as a normal difference, because
the output is not in the pull request. So the check compares it with `build/main`, and
writes in its summary what differs for each model. `snapshot.yml`, the first page and the STEP
files are not compared: they hold a time or a commit, and differ every time. The page and the
source of a model are not compared either: the pull request itself shows what changed there.

**Models that use another one.** The page of a model links to the source of every model that it
imports. That source is in the folder of the other model, and is not copied twice.

**Who may write.** Only the last job of the workflow. It does not run the code of the pull
request.

**Never change a source here.** Change it in `main`; the next output replaces the copy.

**Limit.** The output of an old version is gone. Check out that version and measure again.
