"""Running of functions as CLI programs."""

import sys
from collections.abc import Sequence
from typing import Any, NoReturn

from .parser import Func, parse_func_args


def run(
    *callables: Func[Any],
    args: Sequence[str] | None = None,
    prog: str | None = None,
    description: str | None = None,
    epilog: str | None = None,
    version: str | None = None,
) -> NoReturn:
    """Runs a CLI program with the callables as run options, and exits.

    The return value of the selected function is printed to stdout, unless it is None. This function
    never returns, so code after it is not executed.

    Logging is only configured if the CLI user passes a flag for how much is logged. It then sets
    the level of the root logger, and adds a handler that writes to stderr if there is none.

    Args:
        callables: Callable functions possible to run (choose) from CLI.
        args: The CLI arguments to parse, or sys.argv if None.
        prog: The name of the program.
        description: The description of the program, shown when using help flags.
        epilog: The program epilog (bottom of the program description).
        version: The version of the program, printed by --version. The flag only exists if provided.

    Raises:
        ValueError: If functions share the same name, or have a banned parameter name, or a
            parameter name that clashes with the negated flag of another.
        TypeError: If any function has an unsupported parameter, even if it is not selected.
        SystemExit: With status 0 when the function completes, whatever it returns. Also if the CLI
            arguments are invalid, or help or the version is requested. Exceptions raised by the
            function itself, including SystemExit, are propagated unchanged.
    """
    func, kwargs = parse_func_args(
        *callables,
        args=args,
        prog=prog,
        description=description,
        epilog=epilog,
        version=version,
    )
    result = func(**kwargs)
    if result is not None:
        print(result)

    sys.exit(0)
