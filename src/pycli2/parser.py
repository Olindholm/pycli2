"""Parsing of command line arguments, based on function typing."""

import logging
import sys
from argparse import (
    SUPPRESS,
    Action,
    ArgumentError,
    ArgumentParser,
    Namespace,
    RawDescriptionHelpFormatter,
)
from collections.abc import Callable, Iterable, Mapping, Sequence
from collections.abc import Set as AbstractSet
from enum import Enum
from inspect import Parameter, Signature, cleandoc, signature
from types import NoneType, UnionType
from typing import Annotated, Any, Literal, TypeVar, Union, get_args, get_origin

from pydantic import BeforeValidator, PydanticUserError, TypeAdapter, ValidationError
from pydantic_core import SchemaError
from typing_extensions import override

# Unlike the functions of the logging module, this does not configure logging when it is used.
logger = logging.getLogger(__name__)

R = TypeVar("R")
"""Return type of a function."""

Func = Callable[..., R]
"""Function that can be run from the CLI."""

FUNC_DEST = "__FUNC__"
"""Name which the selected function is stored as, among the parsed arguments."""

BANNED_KEYWORDS = (FUNC_DEST,)
"""Parameter names that functions cannot have."""

OutputFormat = Literal["text", "json"]
"""How the result of the function is printed."""

DEFAULT_OUTPUT_FORMAT: OutputFormat = "text"
"""How the result is printed if the CLI user does not choose."""

OUTPUT_FORMAT_DEST = "output format"
"""Name which the output format is stored as. No parameter can have it, as it contains a space."""

LOG_LEVEL_DEST = "log level"
"""Name which the log level is stored as. No parameter can have it, as it contains a space."""

LOG_LEVEL_FLAGS = {
    ("-qq",): "CRITICAL",
    ("-q", "--quiet"): "ERROR",
    ("-v", "--verbose"): "INFO",
    ("-vv",): "DEBUG",
}
"""Flags of the Base Argument that sets how much is logged, and their levels.

The double ones are flags of their own, not repetitions.
"""


def parse_func_args(
    *callables: Func[R],
    args: Sequence[str] | None,
    prog: str | None = None,
    description: str | None = None,
    epilog: str | None = None,
    version: str | None = None,
) -> tuple[Func[R], dict[str, Any], OutputFormat]:
    """Parses CLI arguments into the selected function and its arguments, without running it.

    The flags for how much is logged take effect immediately, on the root logger.

    Args:
        callables: Callable functions possible to select from CLI.
        args: The CLI arguments to parse, or sys.argv if None.
        prog: The name of the program.
        description: The description of the program, shown when using help flags.
        epilog: The program epilog (bottom of the program description).
        version: The version of the program, printed by --version. The flag only exists if provided.

    Returns:
        The selected function, the keyword arguments to call it with, and how to print its result.
        Values from the CLI are validated, while defaults are passed unchanged.

    Raises:
        ValueError: If functions share the same name, or have a banned parameter name, or a
            parameter name that clashes with the negated flag of another.
        TypeError: If any function has an unsupported parameter, even if it is not selected.
        SystemExit: If the CLI arguments are invalid, or help or the version is requested.
    """
    if args is None:
        args = sys.argv[1:]

    rootparser = ArgumentParser(
        prog=prog,
        description=description,
        epilog=epilog,
        allow_abbrev=False,
    )
    rootparser.add_argument(
        "--outs",
        action=BaseArgumentAction,
        dest=OUTPUT_FORMAT_DEST,
        choices=get_args(OutputFormat),
        help=f"how to print the result (default: {DEFAULT_OUTPUT_FORMAT})",
    )
    _add_log_level_flags(rootparser)
    if version is not None:
        rootparser.add_argument("--version", action=VersionAction, version=version)

    subparser = rootparser.add_subparsers(
        title="Function to run",
        description="Run the selected function by entering it's name.",
        help="For more function specific info, select it and add -h/--help after it.",
        dest=FUNC_DEST,
        required=True,
        metavar="FUNC",
    )

    funcs = _format_funcs(*callables)
    for name, (func, sig) in funcs.items():
        description = _get_description(func)
        funcparser = subparser.add_parser(
            name,
            # Argparse always formats help, but descriptions only if they contain %(prog).
            description=_escape_help(description) if "%(prog)" in description else description,
            help=_escape_help(description.split("\n")[0]),
            formatter_class=RawDescriptionHelpFormatter,
            allow_abbrev=False,
        )

        for key, param in sig.parameters.items():
            if key in BANNED_KEYWORDS:
                raise ValueError(f"Function has a banned keyword {key}!")

            annotation: type = param.annotation
            try:
                _check_parameter(param)
                shape_kwargs = _get_shape_kwargs(annotation)
                # Fails for types that Pydantic cannot validate.
                _get_type_adapter(annotation)
            except TypeError as e:
                raise TypeError(f"Function {name} has an unsupported parameter {key}: {e}!") from e

            if takes_no_value(annotation) and (negated := f"no_{key}") in sig.parameters:
                raise ValueError(
                    f"Function {name} cannot have both parameters {key} and {negated}, "
                    f"as {_get_flag(negated)} is the negated flag of {key}!"
                )

            required = param.default == Parameter.empty

            funcparser.add_argument(
                _get_flag(key),
                dest=key,
                # Actions add to the default, rather than replace it. Omitted arguments must instead
                # be absent, and get their default after parsing.
                default=SUPPRESS,
                required=required,
                help=None if required else _escape_help(f"(default: {param.default})"),
                **shape_kwargs,
            )

    cliargs = vars(rootparser.parse_args(args))
    name = cliargs.pop(FUNC_DEST)
    func, sig = funcs[name]
    kwargs: dict[str, Any] = {}
    errors: list[str] = []
    for key, param in sig.parameters.items():
        if key not in cliargs:
            # Only validate what the CLI user enters, defaults are up to the developer.
            kwargs[key] = param.default
            continue

        value = cliargs[key]
        try:
            kwargs[key] = _validate_type(value, param.annotation)
        except ValidationError as e:
            message = _format_validation_error(e, value)
            errors.append(f"argument {_get_flag(key)}: {message}")

    if errors:
        message = errors[0] if len(errors) == 1 else "\n  ".join(["invalid arguments:", *errors])
        subparser.choices[name].error(message)

    return func, kwargs, cliargs.get(OUTPUT_FORMAT_DEST, DEFAULT_OUTPUT_FORMAT)


def _add_log_level_flags(parser: ArgumentParser) -> None:
    group = parser.add_mutually_exclusive_group()
    for flags, level in LOG_LEVEL_FLAGS.items():
        help = f"log {level} and above"
        group.add_argument(
            *flags, action=LogLevelAction, dest=LOG_LEVEL_DEST, const=level, help=help
        )


def _check_parameter(param: Parameter) -> None:
    """Checks that the parameter can be passed by name, and has a type annotation.

    Raises:
        TypeError: If the parameter is not supported.
    """
    if param.kind not in (Parameter.POSITIONAL_OR_KEYWORD, Parameter.KEYWORD_ONLY):
        raise TypeError(f"{param.kind.description} parameters are not supported")

    if param.annotation is Parameter.empty:
        raise TypeError("it has no type annotation")


def _get_flag(key: str) -> str:
    return f"--{key.replace('_', '-')}"


def _get_description(func: Func[Any]) -> str:
    """Returns the part of the docstring before its ``Args:`` section."""
    lines = cleandoc(func.__doc__ or "").split("\n")
    if "Args:" in lines:
        lines = lines[: lines.index("Args:")]

    return "\n".join(lines).strip()


def _escape_help(text: str) -> str:
    return text.replace("%", "%%")


def _format_funcs(*callables: Func[R]) -> dict[str, tuple[Func[R], Signature]]:
    funcs: dict[str, tuple[Func[R], Signature]] = {}
    for callable in callables:
        name = callable.__name__

        if name in funcs:
            raise ValueError(f"Cannot have the same function name ({name}) twice!")

        funcs[name] = callable, signature(callable, eval_str=True)

    return funcs


def _get_shape_kwargs(annotation: Any) -> dict[str, Any]:
    """Returns the keyword arguments for add_argument that depend on the shape."""
    if takes_no_value(annotation):
        return {"action": NoValueAction}

    action, nargs = get_argtype(get_types(annotation))
    return {"action": action, "nargs": nargs, "metavar": get_metavar(annotation)}


def takes_no_value(annotation: Any) -> bool:
    """Returns whether the argument is only a flag, or its negated flag.

    That is when the only type of the annotation is bool, ignoring None. Other annotations that
    accept a bool, such as ``bool | str`` and ``Literal[True]``, need a value to tell which one.
    """
    origin, args = get_origin(annotation), get_args(annotation)

    if origin is Annotated:
        return takes_no_value(args[0])

    if origin is Union or origin is UnionType:
        return all(takes_no_value(arg) for arg in args if arg is not NoneType)

    return annotation is bool


ArgType = tuple[str | type[Action] | None, int | str | None]
"""The action and nargs, as used by :py:meth:`argparse.ArgumentParser.add_argument`."""


def get_argtype(types: Iterable[type]) -> ArgType:
    """Returns the argparse action and nargs that fits the types.

    Args:
        types: The types which the argument accepts. None is ignored.

    Raises:
        TypeError: If the types have different shapes, e.g. both a string and a list.
    """
    nullable = NoneType in types
    if nullable:
        types = set(types)
        types.discard(NoneType)

    if all(is_sequenceish(type_) for type_ in types):
        return "extend", "+"
    if all(is_mapish(type_) for type_ in types):
        return MapAction, "+"

    if any(is_sequenceish(type_) or is_mapish(type_) for type_ in types):
        raise TypeError(f"its type mixes {_format_shapes(types)}")

    return None, None


def _format_shapes(types: Iterable[type]) -> str:
    """Returns all shapes among the types, e.g. ``single value and multiple values``."""
    sequenceish = {type_ for type_ in types if is_sequenceish(type_)}
    mapish = {type_ for type_ in types if is_mapish(type_)}
    single = set(types) - sequenceish - mapish

    shapes = {"single value": single, "multiple values": sequenceish, "key-value pairs": mapish}
    *others, last = [shape for shape, members in shapes.items() if members]
    return f"{', '.join(others)} and {last}"


def is_sequenceish(type_: type) -> bool:
    """Returns whether the type is sequence(ish).

    Sequence(ish) meaning types such as tuples, lists, sets, etc. Strings and bytes are excluded.
    Mappings are technically sequences but are also excluded.
    """
    return issubclass(type_, (Sequence, AbstractSet)) and not issubclass(type_, (str, bytes))


def is_mapish(type_: type) -> bool:
    """Returns whether the type is map(ish).

    Map(ish) meaning basically a map, such as dicts.
    """
    return issubclass(type_, Mapping)


class NoValueAction(Action):
    """Argparse action that stores True for the flag, and False for its negated flag.

    Unlike :py:class:`argparse.BooleanOptionalAction`, this supports names starting with ``no_``.
    """

    def __init__(self, option_strings: Sequence[str], dest: str, **kwargs: Any):
        (flag,) = option_strings
        negated_flag = f"--no-{flag.removeprefix('--')}"
        super().__init__([flag, negated_flag], dest, nargs=0, **kwargs)

    @override
    def format_usage(self) -> str:
        return " | ".join(self.option_strings)

    @override
    def __call__(
        self,
        parser: ArgumentParser,
        namespace: Namespace,
        values: str | Sequence[Any] | None,
        option_string: str | None = None,
    ) -> None:
        setattr(namespace, self.dest, option_string == self.option_strings[0])


class VersionAction(Action):
    """Argparse action that prints the version exactly as provided, and exits.

    Unlike the ``version`` action of argparse, which wraps and formats the text.
    """

    def __init__(self, option_strings: Sequence[str], dest: str, version: str):
        help = "show the version of the program and exit"
        # Nothing is stored, so it cannot clash with a parameter of the same name.
        super().__init__(option_strings, dest=SUPPRESS, default=SUPPRESS, nargs=0, help=help)
        self.version = version

    @override
    def __call__(
        self,
        parser: ArgumentParser,
        namespace: Namespace,
        values: str | Sequence[Any] | None,
        option_string: str | None = None,
    ) -> None:
        print(self.version)
        parser.exit()


class BaseArgumentAction(Action):
    """Argparse action that stores the value of a Base Argument, which cannot be repeated.

    Its dest must contain a space, so that it cannot clash with a parameter.
    """

    def __init__(self, option_strings: Sequence[str], dest: str, **kwargs: Any):
        super().__init__(option_strings, dest, default=SUPPRESS, **kwargs)

    @override
    def __call__(
        self,
        parser: ArgumentParser,
        namespace: Namespace,
        values: str | Sequence[Any] | None,
        option_string: str | None = None,
    ) -> None:
        if hasattr(namespace, self.dest):
            raise ArgumentError(self, "cannot be repeated")

        setattr(namespace, self.dest, values)


class LogLevelAction(BaseArgumentAction):
    """Argparse action that sets the level of the root logger, and ensures that it has a handler.

    This happens immediately, so that it applies to the parsing of the function's arguments.
    """

    def __init__(self, option_strings: Sequence[str], dest: str, const: str, help: str):
        super().__init__(option_strings, dest, nargs=0, const=const, help=help)

    @override
    def __call__(
        self,
        parser: ArgumentParser,
        namespace: Namespace,
        values: str | Sequence[Any] | None,
        option_string: str | None = None,
    ) -> None:
        # Argparse only rejects different flags of a mutually exclusive group, not repeated ones.
        super().__call__(parser, namespace, self.const, option_string)
        # Adds a handler that writes to stderr, but does nothing if there already is one.
        logging.basicConfig(format="%(message)s")
        logging.getLogger().setLevel(self.const)


class MapAction(Action):
    """Argparse action that collects KEY=VALUE arguments into a dict."""

    def __init__(self, option_strings: str, dest: str, nargs: str | None, **kwargs: Any):
        if nargs is None:
            raise ValueError("nargs must be provided!")

        super().__init__(option_strings, dest, nargs, **kwargs)

    @override
    def __call__(
        self,
        parser: ArgumentParser,
        namespace: Namespace,
        values: Sequence[str],  # type: ignore[override] # This is ensured by __init__
        option_string: str | None = None,
    ) -> None:
        map = getattr(namespace, self.dest, None) or {}

        for value in values:
            if "=" not in value:
                parser.error(f"argument {option_string or self.dest}: expected KEY=VALUE")
            k, v = value.split("=", 1)

            if k in map:
                msg = f"Mapping key {k} was provided more than once. Last value will be used."
                logger.warning(msg)

            map[k] = v

        setattr(namespace, self.dest, map)


def get_types(*annotations: type) -> tuple[type, ...]:
    """Returns the plain types of the annotations.

    Unions are split into their members, and generics are reduced to their origin. E.g.
    ``list[int] | None`` becomes ``(list, NoneType)``. Literals are reduced to the types of their
    values, ``Any`` to ``object``, and ``Annotated`` to the type without its metadata.

    Raises:
        TypeError: If an annotation is not a class, e.g. a ``NewType``.
    """
    types: list[type] = []

    for annotation in annotations:
        origin = get_origin(annotation)

        if origin is Union or origin is UnionType:
            types.extend(get_types(*get_args(annotation)))

        elif origin is Annotated:
            types.extend(get_types(get_args(annotation)[0]))

        elif origin is Literal:
            # Many values often share the same type, include it only once.
            types.extend(dict.fromkeys(type(value) for value in get_args(annotation)))

        elif origin is not None:
            types.append(origin)

        elif annotation is Any:
            # Any is not a class until Python 3.11.
            types.append(object)

        else:
            _require_class(annotation)
            types.append(annotation)

    return tuple(types)


def _require_class(annotation: Any) -> None:
    if not isinstance(annotation, type):
        raise TypeError(f"{annotation!r} is not a class")


def get_metavar(annotation: Any) -> str:
    """Returns the placeholder shown in the help, for each value of the annotation.

    E.g. ``INT`` for both ``int`` and ``list[int] | None``, ``KEY=VALUE`` for dicts, and
    ``{red,blue}`` for ``Literal["red", "blue"]``.

    Raises:
        TypeError: If an annotation, or an item of a collection, is not a class, e.g. a ``NewType``.
    """
    origin, args = get_origin(annotation), get_args(annotation)

    if annotation is Any:
        return "VALUE"

    if origin is Annotated:
        return get_metavar(args[0])

    if origin is Union or origin is UnionType:
        return _join_metavars(args)

    if origin is Literal:
        return _get_literal_metavar(args)

    type_ = origin or annotation
    _require_class(type_)
    if is_mapish(type_):
        return "KEY=VALUE"
    if is_sequenceish(type_):
        return _join_metavars(args) if args else "VALUE"

    return type_.__name__.upper()


def _join_metavars(annotations: Iterable[Any]) -> str:
    """Returns the unique metavars of the annotations, without None and the ... of tuples."""
    metavars = [get_metavar(arg) for arg in annotations if arg not in (NoneType, Ellipsis)]
    return "|".join(dict.fromkeys(metavars))


def _get_literal_metavar(literals: Iterable[Any]) -> str:
    values = [value.value if isinstance(value, Enum) else value for value in literals]
    texts = [str(value) for value in values if value is not None]

    # Argparse can crash when wrapping the usage, if a metavar has unusual whitespace.
    if any(text != " ".join(text.split()) for text in texts):
        return _join_metavars(type(value) for value in values)

    return "{" + ",".join(texts) + "}"


def _validate_type(value: Any, annotation: type) -> Any:
    return _get_type_adapter(annotation).validate_python(value)


def _get_type_adapter(annotation: Any) -> TypeAdapter[Any]:
    try:
        return TypeAdapter(_convert_literals(annotation))
    except (PydanticUserError, SchemaError) as e:
        # Pydantic's own message is about configuring models, but remains visible as the cause.
        raise TypeError(f"Pydantic cannot validate {annotation!r}") from e


def _format_validation_error(error: ValidationError, value: Any) -> str:
    """Returns a single line message of all errors, including which items of the value failed."""
    messages: list[str] = []
    for details in error.errors():
        item = _get_failed_item(details["loc"], value)
        if item is None and details["type"] == "missing":
            part = details["loc"][-1]
            item = str(part + 1) if isinstance(part, int) else repr(part)

        messages.append(details["msg"] if item is None else f"item {item}: {details['msg']}")

    # Members of a union often fail for the same reason, include it only once.
    return "; ".join(dict.fromkeys(messages))


def _get_failed_item(loc: tuple[int | str, ...], value: Any) -> str | None:
    """Returns the item at the error location, as entered in the CLI, or None if there is none.

    The location also has parts which are not items, e.g. the failing member of a union.
    """
    for part in loc:
        if isinstance(value, dict) and part in value:
            return repr(f"{part}={value[part]}")
        if isinstance(value, list) and isinstance(part, int) and part < len(value):
            return repr(value[part])

    return None


def _convert_literals(annotation: Any) -> Any:
    """Returns the annotation with its literals, however nested, accepting CLI strings.

    Pydantic does not convert values to match a literal, e.g. ``"1"`` is not valid for
    ``Literal[1]``.
    """
    origin, args = get_origin(annotation), get_args(annotation)

    if origin is Literal:
        return Annotated[annotation, BeforeValidator(lambda value: _to_literal(value, args))]

    converted = tuple(_convert_literals(arg) for arg in args)
    if converted == args:
        return annotation

    return Union[converted] if origin is UnionType else origin[converted]  # noqa: UP007


def _to_literal(value: Any, literals: tuple[Any, ...]) -> Any:
    """Returns the literal that the string represents, or the value unchanged if there is none."""
    if not isinstance(value, str) or value in literals:
        return value

    for literal in literals:
        try:
            if TypeAdapter(type(literal)).validate_python(value) == literal:
                return literal
        except ValidationError:
            pass

    return value
