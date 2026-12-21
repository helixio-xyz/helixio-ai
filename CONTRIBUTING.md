# Contributing

Use synthetic inputs for every issue, pull request and regression test.

## When CI runs

[Synthetic regression](.github/workflows/regression.yml) runs on every pull
request and on every push to `main`. Run it manually from the Actions tab for
any other branch.

- Merge through pull requests so the checks run before `main` changes.
- The workflow installs `helixio` and `helixio-connect` from PyPI and reads the
  examples from the matching `helixio` release tag. Update that `ref`, the
  `helixio` pin in `pyproject.toml` and `REVISION` in `helixio_ai/catalog.py`
  together when moving to a new release.
- Tests read the skill guides under `skills/`, so a change to those is not
  exempt. Add `[skip ci]` to a commit message only when no test reads the
  files it touches.
