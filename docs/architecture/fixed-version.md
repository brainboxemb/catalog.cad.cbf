---
id: ARCH-VERSION-01
title: The catalog uses one fixed version of CBF
status: accepted
proven_by: [tests/test_models.py]
---

# The catalog uses one fixed version of CBF

**Problem.** CBF still changes often. If the catalog always took the newest version, a model
could break without any change here, and nobody would know which change did it.

**Choice.** `pyproject.toml` names one commit of CBF, of a release or of a snapshot between two
releases. That also fixes the version of the Python library of SolidCraft. We only raise it on
purpose, in a commit of its own. Changes to models may be in the same pull request, as separate
commits. [How to do that](../../CONTRIBUTING.md#a-new-version-of-cbf) is in CONTRIBUTING.md.

The first page of the output and `snapshot.yml` show the version, such as `0.1.0` or
`0.2.0.dev3+g1a2b3c4`.
[CBF explains the numbers](https://github.com/brainboxemb/lib.py.cad.cbf/blob/main/tools/docs/version.md).

**Limit.** The CAD programs on GitHub come from the images `cad-solidcraft` and
`cad-mitcad`. Keep their version in `.github/workflows/check.yml` equal to the one that CBF
uses in its own workflows. `snapshot.yml` in the output says which versions really ran.
