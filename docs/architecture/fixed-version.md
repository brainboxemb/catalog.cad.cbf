---
id: ARCH-VERSION-01
title: The catalog uses one fixed version of CBF
status: accepted
proven_by: [tests/test_models.py]
---

# The catalog uses one fixed version of CBF

**Problem.** CBF still changes often. If the catalog always took the newest version, a model
could break without any change here, and nobody would know which change did it.

**Choice.** `pyproject.toml` names one commit of CBF. That also fixes the version of
SolidCraft. We only raise it on purpose, in a pull request of its own:

1. Change the commit in `pyproject.toml`, and install again.
2. Run `python -m catalog update`. It measures every model in both programs.
3. Look at the difference in git: `measured.yml` and the pictures show what changed. An
   unexpected volume or size fails, and then nothing is written.

The tests refuse a new commit without new measurements.

**Limit.** The CAD programs on GitHub come from the images `cad-solidcraft` and
`cad-mitcad`. Keep their version in `.github/workflows/check.yml` equal to the one that CBF
uses in its own workflows.
