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


.. _results:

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
- **1** if the function raises an error. Its traceback is shown, and no result is printed. Also if the result
  cannot be encoded as :ref:`JSON <json-output>`.
- **2** if the arguments are :ref:`invalid <invalid-values>`.


Base Arguments
--------------

Base Arguments are passed to the program itself, before the function name, and work with any function:

- :code:`--outs` sets :ref:`how the result is printed <json-output>`.
- :code:`-qq`, :code:`-q`, :code:`-v`, and :code:`-vv` set :ref:`how much is logged <logging>`.
- :code:`--version` prints :ref:`the version <version>`, if you provide one.

They are listed in the help of the program. Different ones can be combined, but it is a usage error to repeat
:code:`--outs` or the flags for logging.

They never clash with the parameters of a function, whose flags are passed after the function name. A function
can for example have a parameter named :code:`outs`, and both can be passed in the same command.


.. _json-output:

JSON output
-----------

Pass :code:`--outs json` to print the result as JSON, so that another program can read it. The default is
:code:`--outs text`, as described :ref:`above <results>`.

.. literalinclude:: examples/inspect_file.py

.. code-block:: console

   $ python inspect_file.py inspect --path a.txt
   FileInfo(name='a.txt', tags={'text'})
   $ python inspect_file.py --outs json inspect --path a.txt
   {"name":"a.txt","tags":["text"]}

- The JSON is always on a single line. It is :code:`null` if the function returns :code:`None`.
- The result is encoded by `Pydantic <https://docs.pydantic.dev/>`__, which supports dataclasses, Pydantic
  models, paths, dates, sets, and more.
- Anything printed while the function runs goes to stderr instead, so that **stdout only has the JSON**. This applies to
  everything written to Python's :code:`sys.stdout`, but **output from subprocesses is not redirected**.
  Capture it, or pass :code:`stdout=sys.stderr` to :code:`subprocess.run`. Logging handlers that were created
  with :code:`sys.stdout` before :code:`pycli2.run` are not redirected either, so let them write to stderr.
- If the result cannot be encoded, an error on stderr says that the function completed, and the exit status
  is 1.

The redirection is only a safeguard, for when a function or a library that it uses prints anyway.
:ref:`Don't use print <no-print>` in your own functions.


.. _logging:

Logging
-------

Functions can log with the standard `logging <https://docs.python.org/3/library/logging.html>`__ module.
Every CLI has flags for how much of it is shown:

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
   a.txt already exists
   $ python download.py -v download --file a.txt
   Downloading a.txt
   a.txt already exists
   $ python download.py -q download --file a.txt

The flags set the level of the root logger, and add a handler that writes to stderr if there is none. Only the
messages are written, without the level or the name of the logger. This means that:

- **Logs from third-party libraries are also shown** with :code:`-v` and :code:`-vv`.
- The result, and :ref:`anything printed <no-print>`, are not affected.
- Without any of the flags, logging is not touched. Python then writes warnings and above to stderr, also as only
  the messages.

Log with a logger of your own, from :code:`logging.getLogger(__name__)`, as in the example. Functions of the module
itself, such as :code:`logging.warning`, make Python configure logging if nothing else has. Without any of the
flags, messages then look like :code:`WARNING:root:a.txt already exists`.


Configure logging
~~~~~~~~~~~~~~~~~

You can set up logging however you like, such as with another format, or with handlers that write to a file.
Do it before :code:`pycli2.run`:

.. literalinclude:: examples/backup.py

.. code-block:: console

   $ python backup.py backup --file a.txt
   [WARNING] a.txt is empty
   $ python backup.py -v backup --file a.txt
   [INFO] Copying a.txt
   [WARNING] a.txt is empty

If the root logger has a handler, PyCLI2 keeps it and adds none of its own. The flags then only set the level of the
root logger, so a level set on a handler or on another logger still applies.

If you instead call :code:`logging.basicConfig` in the function, it has no effect when one of the flags is passed, as
there already is a handler. Pass :code:`force=True` to replace it.


.. _no-print:

Don't use print
~~~~~~~~~~~~~~~

**Never use** :code:`print` **in your functions.** Return the result, and log everything else:

- **The result** is what the CLI user asked for. If it is returned, it can be shown as text or as
  :ref:`JSON <json-output>`, and the function can also be used from other Python code.
- **Everything else**, such as progress, warnings, and errors, is about how the function got there. If it is
  logged, it has a level, so the CLI user can choose how much of it to see.

Printed text is neither. It has no log level, so :code:`-q` and :code:`-qq` cannot hide it. It is mixed with the
result on stdout, and is missing from the JSON.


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


.. _version:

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
