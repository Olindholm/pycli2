"""Running of functions as CLI programs."""

import sys
from collections.abc import Sequence
from contextlib import redirect_stdout
from typing import Any, NoReturn

from pydantic import TypeAdapter
from pydantic_core import PydanticSerializationError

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

    If the CLI user asks for JSON, the return value is printed as such, even if it is None. What the
    function writes to sys.stdout then goes to stderr.

    Logging is only configured if the CLI user passes a flag for how much is logged. It then sets
    the level of the root logger, and adds a handler that writes only the messages to stderr if
    there is none.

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
        SystemExit: With status 0 when the function completes, whatever it returns, or 1 if the
            result cannot be encoded as the JSON asked for. Also if the CLI arguments are invalid,
            or help or the version is requested. Exceptions raised by the function itself, including
            SystemExit, are propagated unchanged.
    """
    func, kwargs, output_format = parse_func_args(
        *callables,
        args=args,
        prog=prog,
        description=description,
        epilog=epilog,
        version=version,
    )
    if output_format == "json":
        # Keeps stdout to only the JSON. Encoding can also run code, such as that of a generator.
        with redirect_stdout(sys.stderr):
            result = func(**kwargs)
            try:
                output = TypeAdapter(Any).dump_json(result).decode()
            except PydanticSerializationError as e:
                message = f"{func.__name__} completed, but its result could not be encoded as JSON"
                print(f"error: {message}: {e}", file=sys.stderr)
                sys.exit(1)

        print(output)
    else:
        result = func(**kwargs)
        if result is not None:
            print(result)

    sys.exit(0)
