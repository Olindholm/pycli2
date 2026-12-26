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
   Inspecting a.txt
   FileInfo(name='a.txt', tags={'text'})
   $ python inspect_file.py --outs json inspect --path a.txt
   Inspecting a.txt
   {"name":"a.txt","tags":["text"]}

- The JSON is always on a single line. It is :code:`null` if the function returns :code:`None`.
- The result is encoded by `Pydantic <https://docs.pydantic.dev/>`__, which supports dataclasses, Pydantic
  models, paths, dates, sets, and more.
- What the function prints goes to stderr instead, so that **stdout only has the JSON**. This applies to
  everything written to Python's :code:`sys.stdout`, but **output from subprocesses is not redirected**.
  Capture it, or pass :code:`stdout=sys.stderr` to :code:`subprocess.run`. Logging handlers that were created
  with :code:`sys.stdout` before :code:`pycli2.run` are not redirected either, so let them write to stderr.
- If the result cannot be encoded, an error on stderr says that the function completed, and the exit status
  is 1.

The redirection keeps the JSON valid even if a function, or a library that it uses, prints something. Don't
rely on it for messages about what the function is doing, such as progress and warnings. Use
:ref:`logging <logging>` for those, as :ref:`print has no log level <print-or-log>`.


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
   WARNING:root:a.txt already exists
   $ python download.py -v download --file a.txt
   INFO:root:Downloading a.txt
   WARNING:root:a.txt already exists
   $ python download.py -q download --file a.txt

The flags set the level of the root logger, and add a handler that writes to stderr if there is none. This
means that:

- **Logs from third-party libraries are also shown** with :code:`-v` and :code:`-vv`.
- What the function prints, and its result, :ref:`are not affected <print-or-log>`.
- Without any of the flags, logging is not touched, so your own configuration of it applies.


.. _print-or-log:

Print or log?
~~~~~~~~~~~~~

Return the result, and log messages about what the function is doing. Only use :code:`print` for text that is
itself the output of the function, and that is not needed as JSON.

.. list-table::
   :header-rows: 1

   * -
     - Written to
     - With :code:`--outs json`
     - Affected by :code:`-q` and :code:`-v`
   * - Returned result
     - stdout
     - stdout, as JSON
     - No
   * - :code:`logging`
     - stderr, by default
     - stderr, by default
     - Yes
   * - :code:`print`
     - stdout
     - stderr
     - No

Printed text has no log level, also when it is redirected to stderr. It is written as it is, without passing
through :code:`logging`, so not even :code:`-qq` hides it. With the example from :ref:`above <json-output>`:

.. code-block:: console

   $ python inspect_file.py -qq --outs json inspect --path a.txt
   Inspecting a.txt
   {"name":"a.txt","tags":["text"]}

The first line is on stderr, and would be better as :code:`logging.info`. It is then hidden by default, and shown
with :code:`-v`.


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
