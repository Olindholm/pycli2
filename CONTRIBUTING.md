# Contributing

## Documentation

User documentation belongs in [docs/] only. The README is limited to a short introduction,
installation, a minimal usage example, and links. Don't document the same thing in both.

## Install locally

Install in edit mode, with dev dependencies using your python package manager of choice.
E.g. [pip](https://pip.pypa.io/en/stable/installation/) or [uv](https://docs.astral.sh/uv/).

```sh
uv pip install -e .[dev]
```

## Checks

Formatting and linting run with [pre-commit](https://pre-commit.com), locally and in CI.
Install it once to run them on every commit:

```sh
uvx pre-commit install
```

Or run them on all files:

```sh
uvx pre-commit run --all-files
```

## Workflow

Test-driven development is recommended:

1. Write a test for the behavior you want, or one that reproduces the bug.
2. Run it and check that it fails for the expected reason.
3. Write the simplest code that makes it pass.
4. Refactor if needed, keeping the tests green, and repeat.

### Keeping a branch up to date

Merge `master` into your branch, and resolve any conflicts in the merge commit.

```sh
git fetch origin
git merge origin/master
```

Avoid rebasing and force-pushing branches that are already pushed, as it destroys history.

### Breaking changes

Every merge to `master` is released automatically, as a new minor version. A pull request with a
breaking change must therefore also:

1. Set the new major version in [version.txt].
2. Add an entry for it to [CHANGELOG.md], titled e.g. `v2`, with what breaks and how to upgrade.

## Test

Run the type checks and the tests the same way as CI.

```sh
mypy .
pytest --doctest-modules
```

## Build

Build a distribution by setting the `PACKAGE_VERSION` environment variable to the version and run

```sh
PACKAGE_VERSION=1.2.3 uv build
```

If `PACKAGE_VERSION` is not set, the version defaults to the one in [version.txt] with a
`+dev` suffix, e.g. `1+dev`.

The documentation can also be built using the [Sphinx](https://www.sphinx-doc.org).

```sh
sphinx-build -M html docs/ dist/
```

The documentation of all releases is published to GitHub Pages. See
the [github-pages branch](https://github.com/Olindholm/pycli2/tree/github-pages) for how, and for its limitations.

<!-- Full URLs, since this file is also included in the Sphinx documentation. -->
[docs/]: https://github.com/Olindholm/pycli2/tree/master/docs
[CHANGELOG.md]: https://github.com/Olindholm/pycli2/blob/master/CHANGELOG.md
[version.txt]: https://github.com/Olindholm/pycli2/blob/master/version.txt
