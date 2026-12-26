Supported types
===============

How it works
------------

PyCLI2 decides the *shape* of an argument from the type annotation of its parameter. The shape is how
many values the argument takes, and in what form:

- **No value**, such as for ``bool``: ``--verbose`` or ``--no-verbose``
- **Single value**, such as for ``int``: ``--age 5``
- **Multiple values**, such as for ``list[int]``: ``--ages 5 7``
- **Key-value pairs**, such as for ``dict[str, int]``: ``--ages Thor=5 Odin=7``

`Pydantic <https://docs.pydantic.dev/>`__ then converts the values to the annotated type, and validates
them.


Summary
-------

In all tables on this page, the parameter is named ``x``, and the result is the Python value which the
function gets.

.. csv-table::
   :file: tables/summary.csv
   :header-rows: 1

``Finish`` is the enum in the :ref:`example below <single-values>`, and ``Field`` is imported from
Pydantic.


.. _no-value:

No value
--------

A ``bool`` takes no value. Its flag gives ``True``, and its negated flag, which starts with ``--no-``,
gives ``False``. If neither is passed, the default is used, or it is a usage error if there is none.

This only applies if ``bool`` is the only type, ignoring ``None``. Other annotations that accept a
``bool`` need a value, such as ``true`` or ``false``:

.. csv-table::
   :file: tables/novalue.csv
   :header-rows: 1

Your CLI raises a ``ValueError`` when it starts if the negated flag belongs to another parameter, such as
with both ``json: bool`` and ``no_json: str``.


.. _single-values:

Single values
-------------

Use ``Literal`` or an ``Enum`` to only accept certain values:

.. literalinclude:: examples/paint.py

.. code-block:: console

   $ python paint.py paint --color red --coats 2 --finish high-gloss
   Painted 2 coats of red, with finish GLOSSY.

- Values are converted to match the literal, so ``coats`` is the integer ``2``. If both ``2`` and
  ``"2"`` are allowed, the string is used.
- An ``Enum`` is given by its value, not its name. The values should be strings. For integers, use an
  ``IntEnum``.

.. csv-table::
   :file: tables/single.csv
   :header-rows: 1

Other types that Pydantic can parse from a single string generally work too, but are not guaranteed to.
See `Pydantic's documentation of types <https://docs.pydantic.dev/latest/concepts/types/>`__.


Repeated flags
~~~~~~~~~~~~~~

For no value or a single value, the last one is used, without any error or warning. This is the usual convention,
and allows e.g. overriding an argument that is set in a shell alias. For the other shapes, repeated flags add
to each other:

.. csv-table::
   :file: tables/repeated.csv
   :header-rows: 1


Multiple values
---------------

Lists, tuples, sets, and similar collections take one or more values, separated by spaces. Commas do not
separate values. Each value is converted to the type of the items, or remains a string if the annotation
does not have one, such as ``list``.

A tuple such as ``tuple[int, str]`` takes exactly as many values as it has types, while
``tuple[int, ...]`` takes any number of them.


.. _key-value-pairs:

Key-value pairs
---------------

Dicts and other mappings take one or more ``KEY=VALUE`` pairs, separated by spaces:

.. literalinclude:: examples/show.py

.. code-block:: console

   $ python show.py show --details name=Thor "url=https://example.com/?a=b"
   name is Thor
   url is https://example.com/?a=b

If a key is passed more than once, the last value is used, and a warning is logged:

.. code-block:: console

   $ python show.py show --details name=Thor name=Odin
   WARNING:root:Mapping key name was provided more than once. Last value will be used.
   name is Odin

.. important::

   **Keys cannot contain** ``=``. The first ``=`` always separates the key from the value, so
   ``a=b=c`` is read as key ``a`` and value ``b=c``. There is no way to escape it, and quoting does
   not help: ``"a=b"=c`` is the same as ``a=b=c``. Values can contain ``=`` freely.


Unions
------

All types in a union must have the same shape, ignoring ``None``. Pydantic picks the type that matches
best, which is not simply the leftmost one. Values from the CLI are always strings, so ``int | str`` gives a
string, regardless of the order. If several types match equally well, such as ``int`` and ``float`` for
``5``, the leftmost one is used:

.. csv-table::
   :file: tables/unions.csv
   :header-rows: 1


Constraints
-----------

Use ``Annotated`` with Pydantic's ``Field`` to limit which values are valid. Constraints can apply to the
whole argument, or to each item:

.. csv-table::
   :file: tables/constraints.csv
   :header-rows: 1

See `Pydantic's documentation of fields <https://docs.pydantic.dev/latest/concepts/fields/>`__ for all
constraints.


.. _defaults:

Required, optional, and defaults
--------------------------------

An argument is optional only if its parameter has a default. ``x: int | None`` without a default is still
required.

A passed argument replaces the default, it is not added to it.

Defaults are passed to your function unchanged, the same as when calling it directly from Python. They
are neither validated nor converted, so ``path: Path = "a.txt"`` gives the string ``"a.txt"``. Use a
type checker, e.g. `mypy <https://mypy-lang.org/>`__, to find defaults that do not match their type.

.. warning::

   **Avoid mutable default values, such as lists, dicts, and sets.** Python creates the default once,
   when the function is defined, and shares it between all calls. If the function modifies it, the
   change carries over to later calls in the same process.

Python recommends using ``None`` as the default, and assigning the actual default within the function:

.. literalinclude:: examples/shoutout.py

.. code-block:: console

   $ python shoutout.py shoutout
   Shoutout to Thor, Odin!
   $ python shoutout.py shoutout --names Loki
   Shoutout to Loki!

``--help`` then shows the default as ``None``, so describe the actual default in the docstring,
before any ``Args:``.

This is a well-known pitfall, see:

- `Python tutorial: Default Argument Values <https://docs.python.org/3/tutorial/controlflow.html#default-argument-values>`__
- `Python FAQ: Why are default values shared between objects? <https://docs.python.org/3/faq/programming.html#why-are-default-values-shared-between-objects>`__
- `The Hitchhiker's Guide to Python: Mutable Default Arguments <https://docs.python-guide.org/writing/gotchas/#mutable-default-arguments>`__
- `Ruff rule B006 <https://docs.astral.sh/ruff/rules/mutable-parameter-default/>`__
- `Pylint rule W0102 <https://pylint.readthedocs.io/en/stable/user_guide/messages/warning/dangerous-default-value.html>`__


.. _invalid-values:

Invalid values
--------------

Values that do not match the type of the parameter, or its constraints, give a usage error, and exit
code 2:

.. literalinclude:: examples/roll.py

.. code-block:: console

   $ python roll.py roll --sides 0
   usage: roll.py roll [-h] [--sides INT] [--count INT]
   roll.py roll: error: argument --sides: Input should be greater than 0

If several arguments have invalid values, all of them are reported at once:

.. code-block:: console

   $ python roll.py roll --sides abc --count xyz
   usage: roll.py roll [-h] [--sides INT] [--count INT]
   roll.py roll: error: invalid arguments:
     argument --sides: Input should be a valid integer, unable to parse string as an integer
     argument --count: Input should be a valid integer, unable to parse string as an integer

Other mistakes, such as missing required arguments, are found first and reported on their own.


Unsupported types
-----------------

Your CLI raises a ``TypeError`` when it starts, whichever function is selected, if any function has one of
these parameters:

- Parameters without a type annotation, even if they have a default.
- ``*args``, ``**kwargs``, and positional-only parameters.
- Unions that mix shapes, such as ``str | list[str]`` or ``list[str] | dict[str, str]``, also within
  ``Annotated``.
- Annotations that are not classes, such as ``NewType`` and ``TypeVar``. They do work as the keys and
  values of dicts.
- Types that Pydantic cannot validate, such as most custom classes.

.. code-block:: text

   TypeError: Function show has an unsupported parameter tags: its type mixes single value and multiple values!

These are not supported either, but are not always found when the CLI starts:

- Nested collections, such as ``list[list[int]]`` or ``dict[str, list[int]]``.
- Collections parsed from a single string, such as ``Json[list[int]]`` given ``[1,2]``, or a
  ``BeforeValidator`` that splits ``1,2``. The metadata of ``Annotated`` never affects the shape, so a
  list always takes multiple values.
- Pydantic models and dataclasses.
- ``Iterable``. Use ``Sequence`` or ``list`` instead.


Gotchas
-------

- **Values starting with** ``-`` **need** ``=``, such as ``--x=-foo``, since they otherwise look like
  flags. Plain negative numbers, such as ``-5`` and ``-1.5``, work without it, but ``-1e5`` does not on all
  Python versions. ``=`` only passes one value, so repeat the flag to pass several.
- ``None`` **cannot be passed.** It is read as the string ``"None"``. Make it the default instead, and omit
  the argument.

.. csv-table::
   :file: tables/gotchas.csv
   :header-rows: 1
