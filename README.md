# PyCLI2

Python library to auto parse command line args from function typing.

## Overview

This package simplfies the creation of CLI apps, by analysing the typing of python functions and
parsing command line arguments.

## Installation

The python package, both wheel and source distribution is available at
[PyPI pycli2 project](https://pypi.org/project/pycli2/). Install using your python package manager
of choice. E.g. [pip](https://pip.pypa.io/en/stable/installation/) or
[uv](https://docs.astral.sh/uv/).

```sh
uv pip install pycli2
```

## Usage

The package comes with a demo CLI, which the source can be view at
[src/pycli2/\_\_main\_\_.py](src/pycli2/__main__.py). It can be accessed by running

```sh
python -m pycli2 --help
```

In order to make your own CLI, simply import `pycli2` and use the `pycli2.run` function. Provide it
with functions, and it'll automatically create a CLI app from the function typing and function
docstring.

<!-- The example is included in docs/getstarted.rst, and run by tests/test_docs.py. -->
<!-- example start -->

```python
import pycli2


def greet(names: list[str], greeting: str = "Hello", times: int = 1) -> None:
    """Greets everyone by name."""
    for _ in range(times):
        print(f"{greeting} {' and '.join(names)}!")


if __name__ == "__main__":
    pycli2.run(greet)
```

Save it as `greet.py`, and run it:

```console
$ python greet.py greet --names Thor Odin --times 2
Hello Thor and Odin!
Hello Thor and Odin!
```

<!-- example end -->

See the [documentation](https://olindholm.github.io/pycli2/) for more.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

This project is licensed under the [GNU General Public License v3.0 only](LICENSE.md).
