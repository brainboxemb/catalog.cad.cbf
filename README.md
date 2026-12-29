# CBF catalog

Complete CAD models made with [CBF](https://github.com/brainboxemb/lib.py.cad.cbf), each
built and measured in SolidCraft and MitCAD.

**[See the models](models/README.md)**

The library has short examples that show one function. Here are whole parts, made as every
user would make them. They also show what CBF can do already, and what is missing.

## Work on the catalog

```sh
python -m venv .venv
.venv/bin/python -m pip install -e '.[dev]'
```

MitCAD: install version 0.86.0 and put `mitcad-cli` on the PATH, or set `CBF_MITCAD_CLI` to
its path. SolidCraft comes by itself, the first time that you use it.

```sh
pytest                                            # no CAD program needed
ruff check . && ruff format --check .
python -m catalog measure                         # build, and compare with what we expect
python -m catalog measure star --cad solidcraft   # one model, in one program
python -m catalog update                          # measure, and write the pages again
```

`measure` also leaves a picture and a STEP file of every model in `build/`.

## Add a model

1. Start with an issue, and make a branch from `main` with its number in the name.
2. Write `models/<name>/model.py`. Copy the header of another model and change it.
3. Run `python -m catalog update`, and look at the pictures.
4. Turn the issue into the pull request.

- [One folder for each model](docs/architecture/model-folder.md): what is in it, and why
- [One fixed version of CBF](docs/architecture/fixed-version.md): how to raise it

[License](LICENSE.md): the models CC BY-NC-SA 4.0, the other code MIT.
