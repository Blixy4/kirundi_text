# Development

## Layout

```text
kirundi_text/        Python reference (nums.py, dates.py, textnorm.py, cli.py)
js/                  JavaScript port (kirundi.mjs, kirundi.d.ts, test/)
dart/                Dart port (lib/, test/, example/)
tests/               Python tests and the shared vectors.json
tools/               gen_vectors.py, check_dart_tables.py
docs/                this documentation
```

Python is the reference. JavaScript and Dart are line-for-line ports of it.

## Run the tests

```bash
python -m unittest discover -s tests     # Python
cd js && npm test                        # JavaScript
cd dart && dart pub get && dart test     # Dart
python tools/check_dart_tables.py        # Dart accent table vs Unicode
```

All three read the same vectors. `js/test/vectors.json` and `dart/test/vectors.json` are copies of `tests/vectors.json`,
written by the generator; do not edit them by hand.

## Change a rule

1. Edit the table or function in `kirundi_text/nums.py` (or `dates.py`, `textnorm.py`).
2. Make the same change in `js/kirundi.mjs` and `dart/lib/kirundi_text.dart`.
3. Add a hand-written expected case to the `GOLDEN_*` lists in `tools/gen_vectors.py`.
4. Run `python tools/gen_vectors.py`. It refuses to write if the reference disagrees with a golden case.
5. Run all three test suites. CI also fails if the committed vectors are out of date.

## Release

All three packages share a version number.

1. Bump the version in `kirundi_text/__init__.py`, `pyproject.toml`, `js/package.json`, `dart/pubspec.yaml`, `js/kirundi.mjs`, `dart/lib/kirundi_text.dart` and `CITATION.cff`.
2. Update `CHANGELOG.md` and `dart/CHANGELOG.md`.
3. Python: `rm -rf dist build && python -m build && python -m twine upload dist/*`
4. Dart: `cd dart && dart pub publish --dry-run`, then `dart pub publish`
5. JavaScript: `cd js && npm publish --dry-run`, then `npm publish`

PyPI and npm tokens: the first upload of a new PyPI project needs an account-wide token, because a project-scoped token can only be created once the project exists. After the first upload, delete that token and create one scoped to the single project for later releases. Keep tokens out of the repository and out of shell history.
