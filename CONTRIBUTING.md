# How the catalog works

## What it is for

1. **Real models.** Whole parts that somebody could use, not examples of one function.
   Those are in [the library](https://github.com/brainboxemb/lib.py.cad.cbf).
2. **CBF as a user sees it.** A model uses only the public functions. What is awkward or
   missing shows here first, and every model says what it waits for.
3. **A regression test.** Every model says what volume and size we expect, and is measured
   in SolidCraft and MitCAD. A new version of CBF must give the same parts.

## What is where

| Place | What | Who makes it |
| --- | --- | --- |
| `main` | models with their expected values, tests, tools and documents | people |
| [`build/main`](https://github.com/brainboxemb/catalog.cad.cbf/tree/build/main) | pictures, measurements, commands with answers, STEP files, and when and with which versions | GitHub, after every merge |

`build/main` is replaced every time and has no history, so the repository stays small. Never
change it by hand. [More about the output](docs/architecture/output.md).

## Set up

```sh
python -m venv .venv
.venv/bin/python -m pip install -e '.[dev]'
```

SolidCraft comes by itself, the first time that you use it. MitCAD: put `mitcad-cli` on the
PATH, or set `CBF_MITCAD_CLI` to its path. Use the version in
[snapshot.yml](https://github.com/brainboxemb/catalog.cad.cbf/blob/build/main/snapshot.yml).

```sh
pytest                                            # no CAD program needed
ruff check . && ruff format --check .
python -m catalog measure                         # build, and compare with what we expect
python -m catalog measure star --cad solidcraft   # some models, in one program
python -m catalog output                          # make the pages, in build/output/
python -m catalog changes                         # what differs from build/main
```

## Add or change a model

1. Start with an issue, and make a branch from `main` with its number in the name.
2. Write `models/<name>/<name>.py`. Copy the header of another model and change it.
   [What the fields mean](docs/architecture/model-folder.md).
3. Run `python -m catalog measure <name>`, then `output`, and look at the pictures.
4. Turn the issue into the pull request.
5. The summary of the check `Make the output` shows what changed for each model.

To see the pages and pictures of a pull request on GitHub, start the workflow `Check` under
Actions with the number of the pull request. It writes `build/pr-N`, and
GitHub removes that branch when the pull request closes.

## A new version of CBF

The catalog uses [one fixed version](docs/architecture/fixed-version.md), so nothing happens
by itself. To raise it, make a pull request:

1. Read [the changelog of CBF](https://github.com/brainboxemb/lib.py.cad.cbf/blob/main/CHANGELOG.md),
   above all *Change your model*. Change the commit of CBF in `pyproject.toml`, and the version in
   the comment above it. Does CBF use newer images of the CAD
   programs, then change their version in `.github/workflows/check.yml` too. Does a model
   no longer work, then change only what it needs. Make this a commit of its own.
2. GitHub builds, measures and draws **every** model again.
3. The summary shows the old and new versions, and what changed for each model. Is nothing
   different, then it says so. A wrong volume or size fails the check.
4. After the merge `build/main` is made again, with new pictures and a new snapshot.
5. Can CBF now do something that a model waited for? You may change that model in the same
   pull request, but in a commit after the one that raises CBF. Measure after each commit, so
   that you can tell whether a difference comes from CBF or from the model.

## Rules for the code

- Every Python file starts with a text that says what it is for, and refers to a page in
  `docs/architecture/`.
- Every test says in words what it does and what it checks.
