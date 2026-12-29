---
id: ARCH-FOLDER-01
title: Every model has one folder, and you write only model.py
status: accepted
proven_by: [tests/test_models.py, tests/test_headers.py, tests/test_measure.py]
---

# Every model has one folder, and you write only model.py

**Problem.** In the CBPF catalog a model had many files: the model, a description, a page,
expected values, tests and a build file. They repeated each other, and were a lot of work
for a small part.

**Choice.** You write `model.py`. The rest of the folder is made from it.

| File | Who makes it | What it is |
| --- | --- | --- |
| `model.py` | you | the model, and a header that says what it is and what we expect |
| `measured.yml` | `python -m catalog update` | what both programs measured, and with which CBF |
| `solidcraft.png`, `mitcad.png` | the same | the pictures |
| `README.md` | the same | the page that GitHub shows |

The header has these fields:

| Field | What it says |
| --- | --- |
| `title` | the name of the model |
| `source` | where the design comes from |
| `expected` | number of solids, volume in mm³ and the corners in mm, with the `reason`: how we know them |
| `waits_for_cbf` | optional: what we now solve in another way, because CBF cannot do it yet, such as a loop where a pattern belongs |
| `not_here_yet` | optional: what an earlier version of the model had, and this one does not |

**Expected values are never copied from our own measurement**, because then the check
proves nothing. Calculate them, or take them from another source, and say which in `reason`.

**The model uses only the public functions of CBF**, as every user does. When
something is missing, choose the simplest way that works now, and write it in
`waits_for_cbf`. The [overview](../../models/README.md#waits-for-cbf) shows them all, so we
know which models to change when CBF can do it. When it stops a model completely, make an
issue in [the library](https://github.com/brainboxemb/lib.py.cad.cbf/issues).

**Limits of the comparison.** A length may differ 0.0001 mm and a volume 0.05 mm³, as in the
CBPF catalog. A model can give another `volume_limit` in `expected`, and its `reason` says why.
`measured.yml` is rounded to 0.001.
