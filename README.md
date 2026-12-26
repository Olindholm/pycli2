# PyCLI2

Python library to auto parse command line args from function typing.

# Overview

This package simplfies the creation of CLI apps, by analysing the typing of python functions and
parsing command line arguments.

# Installation

The python package, both wheel and source distribution is available at
[PyPI pycli2 project](https://pypi.org/project/pycli2/). Install using your python package manager
of choice. E.g. [pip](https://pip.pypa.io/en/stable/installation/) or
[uv](https://docs.astral.sh/uv/).
```sh
uv pip install pycli2
```

# Usage

The package comes with a demo CLI, which the source can be view at
[src/pycli2/\_\_main\_\_.py](src/pycli2/__main__.py). It can be accessed by running
```sh
python -m pycli2 --help
```

In order to make your own CLI, simply import `pycli2` and use the `pycli2.run` function.
Provide it with functions, and it'll automatically create a CLI app from the function
typing and function docstring.

```python
import pycli2

if __name__ == "__main__":
    # This will expose firstfunc, secondfunc, and thirdfunc to the CLI.
    pycli2.run(
        firstfunc,
        secondfunc,
        thirdfunc,
    )
```

## Dict arguments

Dict parameters are passed as one or more `KEY=VALUE` pairs:

```sh
myapp show --opts name=Thor "url=https://example.com/?a=b"
```

> [!IMPORTANT]
> **Keys cannot contain `=`.** The first `=` always separates the key from the value, so `a=b=c` is
> read as key `a` and value `b=c`. There is no way to escape it, and quoting does not help:
> `"a=b"=c` is the same as `a=b=c`. Values can contain `=` freely.

# Contributing

...

## Install locally

Install in edit mode, with dev dependendencies using your python package manager of choice.
E.g. [pip](https://pip.pypa.io/en/stable/installation/) or [uv](https://docs.astral.sh/uv/).
```sh
uv pip install -e .[dev]
```

## Test

Run the tests the same way as CI. This also runs the Ruff (lint and format) and mypy checks, which
are enabled in [pyproject.toml](pyproject.toml).

```sh
pytest --doctest-modules
```

## Build

Build a distribution by setting the `PACKAGE_VERSION` environment variable to the version and run

```sh
PACKAGE_VERSION=1.2.3 uv build
```

If `PACKAGE_VERSION` is not set, the version defaults to the one in [version.txt](version.txt) with
a `+dev` suffix, e.g. `0.1+dev`.

The documentation can also be built using the [Sphinx](https://www.sphinx-doc.org).

```sh
sphinx-build -M html docs/ dist/
```

The documentation of all releases is published to GitHub Pages. See
the [github-pages branch](https://github.com/Olindholm/pycli2/tree/github-pages) for how, and for its limitations.

# License

This project is licensed under the [GNU General Public License v3.0 only](LICENSE.md).
