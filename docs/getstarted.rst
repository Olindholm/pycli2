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


Your first app
--------------

Import :code:`pycli2`, and pass your functions to :code:`pycli2.run`. It creates a CLI app from the
typing and docstring of each function:

.. include:: ../README.md
   :parser: myst_parser.sphinx_
   :start-after: <!-- example start -->
   :end-before: <!-- example end -->

The name of the function selects which one to run, and the flags are named after its parameters.

See :doc:`types` for which types the parameters can have, and how to pass them, including
:ref:`dicts <key-value-pairs>`, :ref:`literals <single-values>`, :ref:`defaults <defaults>`, and
:ref:`invalid values <invalid-values>`.


Results and exit status
-----------------------

:code:`pycli2.run` prints what the function returns to stdout, as :code:`str(...)`. Nothing is printed
if it returns :code:`None`.

.. literalinclude:: examples/divide.py

.. code-block:: console

   $ python divide.py divide --a 1 --b 2
   0.5
   $ python divide.py divide --a 1 --b 0
   Cannot divide by zero!

:code:`pycli2.run` then exits, so **code after it never executes**. The exit status is:

- **0** when the function completes, whatever it returns.
- **Set by the function** if it calls :code:`sys.exit`, such as 3 in the second command above. No result is
  printed.
- **1** if the function raises an error. Its traceback is shown, and no result is printed.
- **2** if the arguments are :ref:`invalid <invalid-values>`.


Logging
-------

Functions can log with the standard `logging`_ module. Every CLI has flags for how much of it is shown:

.. list-table::
   :header-rows: 1

   * - Flag
     - Shows
   * - :code:`-qq`
     - :code:`CRITICAL` and above
   * - :code:`-q`, :code:`--quiet`
     - :code:`ERROR` and above
   * - :code:`-v`, :code:`--verbose`
     - :code:`INFO` and above
   * - :code:`-vv`
     - :code:`DEBUG` and above

At most one of them can be passed, and it must be before the function name:

.. literalinclude:: examples/download.py

.. code-block:: console

   $ python download.py download --file a.txt
   WARNING:root:a.txt already exists
   $ python download.py -v download --file a.txt
   INFO:root:Downloading a.txt
   WARNING:root:a.txt already exists
   $ python download.py -q download --file a.txt

Functions can still have parameters named :code:`verbose` and :code:`quiet`, whose flags are passed after the
function name.

The flags set the level of the root logger, and add a handler that writes to stderr if there is none. This
means that:

- **Logs from third-party libraries are also shown** with :code:`-v` and :code:`-vv`.
- What the function prints, and its result, are not affected.
- Without any of the flags, logging is not touched, so your own configuration of it applies.

.. _logging: https://docs.python.org/3/library/logging.html


Help
----

:code:`--help` is generated from the function's docstring, types, and defaults:

.. code-block:: console

   $ python greet.py greet --help
   usage: greet.py greet [-h] --names STR [STR ...] [--greeting STR]
                         [--times INT]

   Greets everyone by name.

   options:
     -h, --help            show this help message and exit
     --names STR [STR ...]
     --greeting STR        (default: Hello)
     --times INT           (default: 1)

Only the part of the docstring before ``Args:`` is shown, with its line breaks preserved.


Version
-------

Pass :code:`version` to :code:`pycli2.run`, and :code:`--version` prints it, exactly as provided:

.. literalinclude:: examples/square.py

.. code-block:: console

   $ python square.py --version
   1.2.3

It is passed instead of a function, so functions can still have a parameter named :code:`version`. Without
a provided version, :code:`--version` does not exist.

If your CLI is an installed package, `importlib.metadata.version`_ gives its version.

.. _importlib.metadata.version: https://docs.python.org/3/library/importlib.metadata.html#distribution-versions
