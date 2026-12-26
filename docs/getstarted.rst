Get Started
===========

This package simplfies the creation of CLI apps, by analysing the typing of python functions and
parsing command line arguments.


Installation
------------

The python package, both wheel and source distribution is available at `PyPI pycli2 project`_.
Install using your python package manager of choice. E.g. `pip`_ or `uv`_

.. _PyPI pycli2 project: https://pypi.org/project/pycli2/
.. _pip: https://pip.pypa.io/en/stable/installation/
.. _uv: https://docs.astral.sh/uv/

.. code-block:: console

   $ uv pip install pycli2


Usage
-----

The package comes with a demo CLI, which the source of is:

.. literalinclude:: ../src/pycli2/__main__.py


It can be accessed by running

.. code-block:: console

   $ python -m pycli2 --help

In order to make your own CLI, simply import :code:`pycli2` and use the :code:`pycli2.run` function.
Provide it with functions, and it'll automatically create a CLI app from the function typing and
function docstring.

.. code-block:: python

    import pycli2

    if __name__ == "__main__":
        # This will expose firstfunc, secondfunc, and thirdfunc to the CLI.
        pycli2.run(
            firstfunc,
            secondfunc,
            thirdfunc,
        )


Help
----

:code:`--help` is generated from the function's docstring, types, and defaults:

.. code-block:: python

   def show(name: str, tags: list[str] | None = None, n: int = 3) -> None:
       """Does things.

       Args:
           name: The name.
       """

.. code-block:: console

   $ myapp show --help
   usage: myapp show [-h] --name STR [--tags STR [STR ...]] [--n INT]

   Does things.

   options:
     -h, --help            show this help message and exit
     --name STR
     --tags STR [STR ...]  (default: None)
     --n INT               (default: 3)

Only the part of the docstring before ``Args:`` is shown, with its line breaks preserved.


Dict arguments
--------------

Dict parameters are passed as one or more :code:`KEY=VALUE` pairs:

.. code-block:: console

   $ myapp show --opts name=Thor "url=https://example.com/?a=b"

.. important::

   **Keys cannot contain** ``=``. The first ``=`` always separates the key from the value, so
   ``a=b=c`` is read as key ``a`` and value ``b=c``. There is no way to escape it, and quoting does
   not help: ``"a=b"=c`` is the same as ``a=b=c``. Values can contain ``=`` freely.


Literal arguments
-----------------

Annotate a parameter with ``Literal`` to only accept certain values:

.. code-block:: python

   def paint(color: Literal["red", "blue"], coats: Literal[1, 2] = 1) -> None: ...

.. code-block:: console

   $ myapp paint --color red --coats 2

Values are converted to match the literal, so ``coats`` is the integer ``2``. If both ``2`` and
``"2"`` are allowed, the string is used.


Unsupported parameters
----------------------

Your CLI raises a ``TypeError`` when it starts, whichever function is selected, if any function has a
parameter that is not supported:

.. code-block:: text

   TypeError: Function show has an unsupported parameter tags: its type mixes single value and multiple values!

These are not supported:

- Parameters without a type annotation, even if they have a default.
- ``*args``, ``**kwargs``, and positional-only parameters.
- Unions that mix single values, multiple values, and key-value pairs, such as ``str | list[str]``.
- Annotations that are not classes, such as ``NewType`` and ``TypeVar``. They do work as the keys and values
  of dicts.
- Types that `Pydantic <https://docs.pydantic.dev/>`__ cannot validate, such as most custom classes.


Invalid values
--------------

Values that do not match the type of the parameter give a usage error, and exit code 2:

.. code-block:: console

   $ myapp roll --sides abc
   usage: myapp roll [-h] [--sides INT] [--count INT]
   myapp roll: error: argument --sides: Input should be a valid integer, unable to parse string as an integer

If several arguments have invalid values, all of them are reported at once:

.. code-block:: console

   $ myapp roll --sides abc --count xyz
   usage: myapp roll [-h] [--sides INT] [--count INT]
   myapp roll: error: invalid arguments:
     argument --sides: Input should be a valid integer, unable to parse string as an integer
     argument --count: Input should be a valid integer, unable to parse string as an integer

Other mistakes, such as missing required arguments, are found first and reported on their own.


Default values
--------------

A passed value replaces the default, it is not added to it. Repeated flags add to each other, so
``--names Thor --names Odin`` gives ``["Thor", "Odin"]``.

Defaults are passed to your function unchanged, the same as when calling it directly from Python. They
are neither validated nor converted, so ``path: Path = "a.txt"`` gives the string ``"a.txt"``. Use a
type checker, e.g. `mypy <https://mypy-lang.org/>`__, to find defaults that do not match their type.

.. warning::

   **Avoid mutable default values, such as lists, dicts, and sets.** Python creates the default once,
   when the function is defined, and shares it between all calls. If the function modifies it, the
   change carries over to later calls in the same process.

Python recommends using ``None`` as the default, and assigning the actual default within the function:

.. code-block:: python

   def shoutout(names: list[str] | None = None) -> None:
       """Prints a shoutout to all names (default: Thor and Odin)."""
       if names is None:
           names = ["Thor", "Odin"]

       print(", ".join(names))

``--help`` then shows the default as ``None``, so describe the actual default in the docstring,
before any ``Args:``.

This is a well-known pitfall, see:

- `Python tutorial: Default Argument Values <https://docs.python.org/3/tutorial/controlflow.html#default-argument-values>`__
- `Python FAQ: Why are default values shared between objects? <https://docs.python.org/3/faq/programming.html#why-are-default-values-shared-between-objects>`__
- `The Hitchhiker's Guide to Python: Mutable Default Arguments <https://docs.python-guide.org/writing/gotchas/#mutable-default-arguments>`__
- `Ruff rule B006 <https://docs.astral.sh/ruff/rules/mutable-parameter-default/>`__
- `Pylint rule W0102 <https://pylint.readthedocs.io/en/stable/user_guide/messages/warning/dangerous-default-value.html>`__
