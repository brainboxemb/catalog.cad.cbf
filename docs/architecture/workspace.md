---
id: ARCH-WORKSPACE-01
title: The workspace uses the tools of the catalog
status: accepted
proven_by: [tests/test_output.py, tests/test_measure.py]
---

# The workspace uses the tools of the catalog

**Problem.** In [the workspace](https://github.com/brainboxemb/workspace.cad.cbf) we make new
models, and a finished one moves to the catalog. You want the same pictures and commands there.
A copy of the tools would soon differ from these.

**Choice.** The workspace has no tools of its own. It stands beside the catalog, installs it, and
calls `catalog.__main__.main` with its own `Repository`: a name, a folder, a link, and the
catalog as the repository that it uses. So these are the same in both:

- `measure`, `output` and `changes`, and [the output branch](output.md)
- the version of CBF and of the CAD programs

**What differs.** A model in the workspace may be half done:

| | Catalog | Workspace |
| --- | --- | --- |
| Header | [complete](model-folder.md) | may be missing, or have only some fields |
| Volume and size | must be as expected | compared only when the header has `expected` |
| Import | models of the catalog | models of the workspace, and those of the catalog with a `proj.yml` |

**A model says itself that it uses the catalog**, in
[`proj.yml`](https://github.com/brainboxemb/lib.py.cad.cbf/blob/main/docs/architecture/importing.md)
beside it. The tools do not add the catalog for it. Otherwise a model without the file would build
on GitHub, but not in CBF Editor.

**Limit.** The workspace always takes the newest catalog. When you change `Repository` or `main`,
change `workspace.py` there too.
