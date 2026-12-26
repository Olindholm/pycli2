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
