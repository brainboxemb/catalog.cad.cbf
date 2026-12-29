---
id: ARCH-FOLDER-01
title: A model is one file, and says itself what we expect
status: accepted
proven_by: [tests/test_models.py, tests/test_headers.py, tests/test_measure.py]
---

# A model is one file, and says itself what we expect

**Problem.** In the CBPF catalog a model had many files: the model, a description, a page,
expected values, tests and a build file. They repeated each other, and were a lot of work
for a small part.

**Choice.** You write `models/<name>/<name>.py`. Everything else is made from it, and goes to
[the output branch](output.md). The header of the file has these fields:

| Field | What it says |
| --- | --- |
| `title` | the name of the model |
| `source` | where the design comes from |
| `expected` | number of solids, volume in mm³ and the corners in mm, with the `reason`: how we know them |
| `waits_for_cbf` | optional: what we now solve in another way, because CBF cannot do it yet |
| `not_here_yet` | optional: what an earlier version of the model had, and this one does not |

**Expected values are never copied from our own measurement**, because then the check
proves nothing. Calculate them, or take them from another source, and say which in `reason`.

**The model uses only the public functions of CBF**, as every user does. When something is
missing, choose the simplest way that works now, and write it in `waits_for_cbf`. The first
page of the output shows them all, so we know which models to change when CBF can do it.
When it stops a model completely, make an issue in
[the library](https://github.com/brainboxemb/lib.py.cad.cbf/issues).

**A model can use another one.** The file has the name of the model, so `import star_knob` is ordinary
Python. `models/` is the model path of CBF. `star_knob_luxury.py` is the star knob with one other
setting, and does not repeat the code.

**A volume for each program.** A tapped hole gets another bore in SolidCraft than in MitCAD.
Then `volume` has a value for each, as in `{solidcraft: 7403906.1, mitcad: 7403970.8}`. Only
do this when we know why they differ, and say it in `reason`.

**Limits of the comparison.** A length may differ 0.0001 mm and a volume 0.05 mm³, as in the
CBPF catalog. A model can give another `volume_limit` in `expected`, and its `reason` says
why.
