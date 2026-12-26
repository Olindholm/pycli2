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

   $ uv pip install lumache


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


Dict arguments
--------------

Dict parameters are passed as one or more :code:`KEY=VALUE` pairs:

.. code-block:: console

   $ myapp show --opts name=Thor "url=https://example.com/?a=b"

.. important::

   **Keys cannot contain** ``=``. The first ``=`` always separates the key from the value, so
   ``a=b=c`` is read as key ``a`` and value ``b=c``. There is no way to escape it, and quoting does
   not help: ``"a=b"=c`` is the same as ``a=b=c``. Values can contain ``=`` freely.
