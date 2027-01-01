from collections.abc import Sequence
from collections.abc import Set as AbstractSet
from copy import copy
from enum import Enum
from pathlib import Path
from typing import Annotated, Any, Dict, List, Literal, Optional, Union  # noqa: UP035

import pytest
from pydantic import AnyUrl, Field, TypeAdapter, ValidationError
from pytest import CaptureFixture
from typing_extensions import TypedDict

from pycli2 import run
from pycli2.parser import parse_func_args


def test_simple() -> None:
    # Arrange
    def func(a: str, b: int, c: float) -> None: ...

    args = ["--a", "Hello", "--b", "2", "--c", "9.8"]

    # Act & Assert
    assert parse_func_args(func, args=["func", *args])[:2] == (
        func,
        {"a": "Hello", "b": 2, "c": 9.8},
    )


@pytest.mark.parametrize(
    "args, vars",
    [
        (["--loc", "https://eg.com/file.txt"], {"loc": AnyUrl("https://eg.com/file.txt")}),
        (["--loc", "file.txt"], {"loc": Path("file.txt")}),
        (["--loc", "/root/file.txt"], {"loc": Path("/root/file.txt")}),
        (["--loc", "../file.txt"], {"loc": Path("../file.txt")}),
    ],
)
def test_union(args: Sequence[str], vars: dict[str, Any]) -> None:
    # Arrange
    def func(loc: AnyUrl | Path) -> None: ...

    # Act & Assert
    assert parse_func_args(func, args=["func", *args])[:2] == (func, vars)


def test_defaults() -> None:
    # Arrange
    def func(a: str = "Hello", b: int = 22) -> None: ...

    args = ["--a", "Override"]

    # Act & Assert
    assert parse_func_args(func, args=["func", *args])[:2] == (func, {"a": "Override", "b": 22})


def test_required(capsys: CaptureFixture[str]) -> None:
    # Arrange
    def func(a: str, b: int = 9000) -> None: ...

    args = ["--b", "8000"]

    # Act & Assert
    with pytest.raises(SystemExit) as einfo:
        parse_func_args(func, args=["func", *args])

    assert einfo.value.code == 2

    stdout, stderr = capsys.readouterr()
    assert "the following arguments are required: --a" in stderr


@pytest.mark.parametrize(
    "args, vars",
    [
        (["--names", "Thor", "Odin"], {"names": ("Thor", "Odin")}),
        (["--names", "Thor", "--names", "Odin"], {"names": ("Thor", "Odin")}),
    ],
)
def test_parse_args_tuple(args: Sequence[str], vars: dict[str, Any]) -> None:
    # Arrange
    def func(names: tuple[str, ...]) -> None: ...

    # Act & Assert
    assert parse_func_args(func, args=["func", *args])[:2] == (func, vars)


@pytest.mark.parametrize(
    "args, vars",
    [
        ([], {"names": None}),
        (["--names", "Thor", "Odin"], {"names": ("Thor", "Odin")}),
        (["--names", "Thor", "--names", "Odin"], {"names": ("Thor", "Odin")}),
    ],
)
def test_parse_args_tuple_none(args: Sequence[str], vars: dict[str, Any]) -> None:
    # Arrange
    def func(names: tuple[str, ...] | None = None) -> None: ...

    # Act & Assert
    assert parse_func_args(func, args=["func", *args])[:2] == (func, vars)


@pytest.mark.parametrize(
    "args, vars",
    [
        (["--names", "Thor", "Odin"], {"names": ["Thor", "Odin"]}),
        (["--names", "Thor", "--names", "Odin"], {"names": ["Thor", "Odin"]}),
    ],
)
def test_list(args: Sequence[str], vars: dict[str, Any]) -> None:
    # Arrange
    def func(names: list[str]) -> None: ...

    # Act & Assert
    assert parse_func_args(func, args=["func", *args])[:2] == (func, vars)


@pytest.mark.parametrize(
    "args, vars",
    [
        ([], {"names": None}),
        (["--names", "Thor", "Odin"], {"names": ["Thor", "Odin"]}),
        (["--names", "Thor", "--names", "Odin"], {"names": ["Thor", "Odin"]}),
    ],
)
def test_list_none(args: Sequence[str], vars: dict[str, Any]) -> None:
    # Arrange
    def func(names: list[str] | None = None) -> None: ...

    # Act & Assert
    assert parse_func_args(func, args=["func", *args])[:2] == (func, vars)


@pytest.mark.parametrize(
    "args, vars",
    [
        (["--names", "Thor", "Odin"], {"names": {"Thor", "Odin"}}),
        (["--names", "Thor", "--names", "Odin"], {"names": {"Thor", "Odin"}}),
    ],
)
def test_set(args: Sequence[str], vars: dict[str, Any]) -> None:
    # Arrange
    def func(names: set[str]) -> None: ...

    # Act & Assert
    assert parse_func_args(func, args=["func", *args])[:2] == (func, vars)


@pytest.mark.parametrize(
    "args, vars",
    [
        ([], {"names": None}),
        (["--names", "Thor", "Odin"], {"names": {"Thor", "Odin"}}),
        (["--names", "Thor", "--names", "Odin"], {"names": {"Thor", "Odin"}}),
    ],
)
def test_set_none(args: Sequence[str], vars: dict[str, Any]) -> None:
    # Arrange
    def func(names: set[str] | None = None) -> None: ...

    # Act & Assert
    assert parse_func_args(func, args=["func", *args])[:2] == (func, vars)


@pytest.mark.parametrize(
    "annotation",
    [frozenset[str], frozenset[str] | None, AbstractSet[str]],
)
@pytest.mark.parametrize(
    "args",
    [["--names", "Thor", "Odin"], ["--names", "Thor", "--names", "Odin"]],
)
def test_frozenset_and_abstract_set(annotation: Any, args: Sequence[str]) -> None:
    # Arrange
    def func(names: Any) -> None: ...

    func.__annotations__["names"] = annotation

    # Act & Assert
    assert parse_func_args(func, args=["func", *args])[:2] == (func, {"names": {"Thor", "Odin"}})


@pytest.mark.parametrize(
    "args, vars",
    [
        (
            ["--genders", "Thor=Male", "Freja=Female"],
            {"genders": {"Thor": "Male", "Freja": "Female"}},
        ),
        (
            ["--genders", "Thor=Male", "--genders", "Freja=Female"],
            {"genders": {"Thor": "Male", "Freja": "Female"}},
        ),
    ],
)
def test_dict(args: Sequence[str], vars: dict[str, Any]) -> None:
    # Arrange
    def func(genders: dict[str, str]) -> None: ...

    # Act & Assert
    assert parse_func_args(func, args=["func", *args])[:2] == (func, vars)


@pytest.mark.parametrize(
    "args, vars",
    [
        ([], {"genders": None}),
        (
            ["--genders", "Thor=Male", "Freja=Female"],
            {"genders": {"Thor": "Male", "Freja": "Female"}},
        ),
        (
            ["--genders", "Thor=Male", "--genders", "Freja=Female"],
            {"genders": {"Thor": "Male", "Freja": "Female"}},
        ),
    ],
)
def test_dict_none(args: Sequence[str], vars: dict[str, Any]) -> None:
    # Arrange
    def func(genders: dict[str, str] | None = None) -> None: ...

    # Act & Assert
    assert parse_func_args(func, args=["func", *args])[:2] == (func, vars)


@pytest.mark.parametrize(
    "values, expected",
    [
        (["url=a?b=c"], {"url": "a?b=c"}),
        (["id=a==b", "token=="], {"id": "a==b", "token": "="}),
        (
            ["empty=", "=empty-key", "key=old", "--opts", "key=last"],
            {"empty": "", "": "empty-key", "key": "last"},
        ),
    ],
)
def test_dict_value_separators(values: Sequence[str], expected: dict[str, str]) -> None:
    def show(opts: dict[str, str]) -> None: ...

    args = ["show", "--opts", *values]
    assert parse_func_args(show, args=args)[:2] == (show, {"opts": expected})


@pytest.mark.parametrize("values", [["invalid"], ["key=value", "invalid"]])
def test_dict_missing_separator(values: Sequence[str], capsys: CaptureFixture[str]) -> None:
    def show(opts: dict[str, str]) -> dict[str, str]:
        return opts

    with pytest.raises(SystemExit) as einfo:
        run(show, args=["show", "--opts", *values])

    assert einfo.value.code == 2
    assert "argument --opts: expected KEY=VALUE" in capsys.readouterr().err


@pytest.mark.parametrize(
    "annotation, default, values, expected",
    [
        (list[str], ["a"], ["c"], ["c"]),
        (tuple[str, ...], ("a",), ["c"], ("c",)),
        (set[str], {"a"}, ["c"], {"c"}),
        (dict[str, int], {"a": 1}, ["b=2"], {"b": 2}),
        # Repeated flags accumulate with each other, but not with the default.
        (list[str], ["a"], ["c", "--x", "d"], ["c", "d"]),
        (tuple[str, ...], ("a",), ["c", "--x", "d"], ("c", "d")),
        (set[str], {"a"}, ["c", "--x", "d"], {"c", "d"}),
        (dict[str, int], {"a": 1}, ["b=2", "--x", "c=3"], {"b": 2, "c": 3}),
    ],
)
def test_collection_default(
    annotation: Any, default: Any, values: list[str], expected: Any
) -> None:
    """Passed values must replace the default, without modifying it."""

    # Arrange
    def func(x: Any = default) -> None: ...

    func.__annotations__["x"] = annotation
    original = copy(default)

    # Act & Assert
    assert parse_func_args(func, args=["func", "--x", *values])[:2] == (func, {"x": expected})
    assert default == original
    assert parse_func_args(func, args=["func"])[:2] == (func, {"x": original})


@pytest.mark.parametrize(
    "annotation, default",
    [
        (int, "invalid"),
        # Convertible, but must not be converted
        (Path, "a.txt"),
        (Literal[1, 2], "1"),
        # Mutable, but must not be copied
        (list[str], ["a"]),
    ],
)
def test_default_is_unchanged(annotation: Any, default: Any) -> None:
    """Defaults must be passed as is, the same as when calling the function directly."""

    # Arrange
    def func(x: Any = default) -> None: ...

    func.__annotations__["x"] = annotation

    # Act
    _, kwargs, _ = parse_func_args(func, args=["func"])

    # Assert
    assert kwargs["x"] is default


INVALID_INT = "Input should be a valid integer, unable to parse string as an integer"
INVALID_FLOAT = "Input should be a valid number, unable to parse string as a number"


class Point(TypedDict):
    x: int
    y: int


@pytest.mark.parametrize(
    "annotation, values, message",
    [
        (int, ["abc"], INVALID_INT),
        (int | None, ["abc"], INVALID_INT),
        # The usage error must handle format characters in values
        (list[int], ["%s"], f"item '%s': {INVALID_INT}"),
        # Unions give one error per member
        (int | float, ["abc"], f"{INVALID_INT}; {INVALID_FLOAT}"),
        (Literal[1, 2] | None, ["3"], "Input should be 1 or 2"),
        # Collections include which items failed
        (list[int], ["1", "a", "b"], f"item 'a': {INVALID_INT}; item 'b': {INVALID_INT}"),
        (list[int] | None, ["1", "a"], f"item 'a': {INVALID_INT}"),
        (set[int], ["1", "a"], f"item 'a': {INVALID_INT}"),
        (tuple[int, ...], ["1", "a"], f"item 'a': {INVALID_INT}"),
        (dict[str, int], ["a=1", "b=c"], f"item 'b=c': {INVALID_INT}"),
        (dict[int, int], ["1=1", "b=2"], f"item 'b=2': {INVALID_INT}"),
        # Unions within, and of, collections
        (list[int | float], ["a"], f"item 'a': {INVALID_INT}; item 'a': {INVALID_FLOAT}"),
        (list[int] | set[int], ["1", "a"], f"item 'a': {INVALID_INT}"),
        # Missing items
        (tuple[int, int], ["1"], "item 2: Field required"),
        (Point, ["x=1"], "item 'y': Field required"),
    ],
)
def test_invalid_value(
    annotation: Any, values: list[str], message: str, capsys: CaptureFixture[str]
) -> None:
    """Invalid values must give a usage error for the selected function."""

    # Arrange
    def func(some_arg: Any) -> None: ...

    func.__annotations__["some_arg"] = annotation

    # Act & Assert
    with pytest.raises(SystemExit) as einfo:
        parse_func_args(func, args=["func", "--some-arg", *values], prog="myapp")

    assert einfo.value.code == 2

    stderr = capsys.readouterr().err
    assert stderr.startswith("usage: myapp func ")
    assert stderr.endswith(f"\nmyapp func: error: argument --some-arg: {message}\n")


def test_multiple_invalid_arguments(capsys: CaptureFixture[str]) -> None:
    """All arguments with invalid values must be reported at once."""

    # Arrange
    def func(a: int, b: list[int], some_arg: float, valid: int, default: int = 1) -> None: ...

    # In a different order than the parameters
    args = ["--some-arg", "x", "--valid", "1", "--b", "1", "y", "z", "--a", "%s"]

    # Act & Assert
    with pytest.raises(SystemExit) as einfo:
        parse_func_args(func, args=["func", *args], prog="myapp")

    assert einfo.value.code == 2

    stderr = capsys.readouterr().err
    assert stderr.startswith("usage: myapp func ")
    assert stderr.endswith(
        "\nmyapp func: error: invalid arguments:\n"
        f"  argument --a: {INVALID_INT}\n"
        f"  argument --b: item 'y': {INVALID_INT}; item 'z': {INVALID_INT}\n"
        f"  argument --some-arg: {INVALID_FLOAT}\n"
    )


@pytest.mark.parametrize(
    "annotation, expected",
    [
        (bytes, b"Hello"),
        (bytes | None, b"Hello"),
        (Annotated[bytes, "metadata"], b"Hello"),
    ],
)
def test_bytes(annotation: Any, expected: Any) -> None:
    """Bytes are sequences, but must be a single value, like strings."""

    # Arrange
    def func(x: Any) -> None: ...

    func.__annotations__["x"] = annotation

    # Act & Assert
    assert parse_func_args(func, args=["func", "--x", "Hello"])[:2] == (func, {"x": expected})


@pytest.mark.parametrize(
    "annotation, args, value",
    [
        (Annotated[list[int], Field(min_length=2)], ["1", "2"], [1, 2]),
        (Annotated[list[int], Field(min_length=2)] | None, ["1", "2"], [1, 2]),
        (Annotated[list[int] | None, Field(min_length=2)], ["1", "2"], [1, 2]),
        (Annotated[dict[str, int], Field(min_length=2)], ["a=1", "b=2"], {"a": 1, "b": 2}),
        (Annotated[list[Literal[1, 2]], Field(min_length=2)], ["1", "2"], [1, 2]),
    ],
)
def test_annotated_collections(annotation: Any, args: Sequence[str], value: Any) -> None:
    """Metadata must not affect how many values are accepted, and must still be validated."""

    # Arrange
    def func(x: Any) -> None: ...

    func.__annotations__["x"] = annotation

    # Act & Assert
    assert parse_func_args(func, args=["func", "--x", *args])[:2] == (func, {"x": value})

    with pytest.raises(SystemExit) as einfo:
        parse_func_args(func, args=["func", "--x", args[0]])

    assert einfo.value.code == 2


def test_validation_error_in_function() -> None:
    """Validation errors raised by the function itself are not usage errors."""

    def func(a: int) -> None:
        TypeAdapter(int).validate_python("invalid")

    with pytest.raises(ValidationError):
        run(func, args=["func", "--a", "1"])


def test_typing_generics() -> None:
    """Typing generics must work all the way from building the parser to validating the values.

    An annotation the parser cannot handle crashes it while it is being built, which breaks every
    command and --help, not just the affected function.

    The noqa comments stop ruff from requiring the built-in forms (e.g. list[str] | None), which
    are different classes at runtime and already covered by the tests above.
    """

    # Arrange
    def func(
        names: Optional[List[str]] = None,  # noqa: UP006, UP045
        ages: Optional[Dict[str, int]] = None,  # noqa: UP006, UP045
        id: Union[int, str] = 0,  # noqa: UP007
        limit: Optional[int] = None,  # noqa: UP045
    ) -> None: ...

    args = ["--names", "Thor", "Odin", "--ages", "Thor=30", "--id", "abc"]

    # Act & Assert
    assert parse_func_args(func, args=["func", *args])[:2] == (
        func,
        {"names": ["Thor", "Odin"], "ages": {"Thor": 30}, "id": "abc", "limit": None},
    )


class Color(Enum):
    RED = "red"
    BLUE = "blue"


@pytest.mark.parametrize(
    "annotation, values, expected",
    [
        (Literal["red", "blue"], ["red"], "red"),
        (Literal["red"] | None, ["red"], "red"),
        (Optional[Literal["red"]], ["red"], "red"),  # noqa: UP045
        # Non-string literals
        (Literal[1, 2], ["2"], 2),
        (Literal[1, 2] | None, ["2"], 2),
        (Literal["auto", 1], ["auto"], "auto"),
        (Literal["auto", 1], ["1"], 1),
        (Literal[1, "1"], ["1"], "1"),
        (Literal[False], ["false"], False),
        (Literal[Color.RED], ["red"], Color.RED),
        # Nested literals
        (list[Literal[1, 2]], ["1", "2"], [1, 2]),
        (List[Literal[1, 2]], ["1", "2"], [1, 2]),  # noqa: UP006
        (list[Literal[1, 2]] | None, ["1", "2"], [1, 2]),
        (tuple[Literal[1, 2], ...], ["1", "2"], (1, 2)),
        (dict[Literal["a"], Literal[1]], ["a=1"], {"a": 1}),
        (list[Annotated[Literal[1, 2], "metadata"]], ["1"], [1]),
    ],
)
def test_literal(annotation: Any, values: list[str], expected: Any) -> None:
    # Arrange
    def func(x: Any) -> None: ...

    func.__annotations__["x"] = annotation

    # Act
    _, kwargs, _ = parse_func_args(func, args=["func", "--x", *values])

    # Assert
    assert kwargs == {"x": expected}
    assert type(kwargs["x"]) is type(expected)


@pytest.mark.parametrize(
    "annotation, value",
    [
        (Literal["red", "blue"], "green"),
        (Literal[1, 2], "3"),
        (Literal[1, 2], "red"),
        (list[Literal[1, 2]], "3"),
    ],
)
def test_literal_invalid(annotation: Any, value: str, capsys: CaptureFixture[str]) -> None:
    # Arrange
    def func(x: Any) -> None: ...

    func.__annotations__["x"] = annotation

    # Act & Assert
    with pytest.raises(SystemExit) as einfo:
        parse_func_args(func, args=["func", "--x", value])

    assert einfo.value.code == 2
    assert "error: argument --x: " in capsys.readouterr().err


def test_any() -> None:
    # Arrange
    def func(x: Any) -> None: ...

    # Act & Assert
    assert parse_func_args(func, args=["func", "--x", "1"])[:2] == (func, {"x": "1"})


@pytest.mark.parametrize("args", [["--help"], ["paint", "--help"]])
def test_literal_help(args: list[str], capsys: CaptureFixture[str]) -> None:
    # Arrange
    def paint(color: Literal["red", "blue"], size: Literal[1, 2] | None = None) -> None: ...

    # Act & Assert
    with pytest.raises(SystemExit) as einfo:
        parse_func_args(paint, args=args)

    assert einfo.value.code == 0
    assert "paint" in capsys.readouterr().out


@pytest.mark.parametrize(
    "args", [["func", "--verb"], ["func", "--no-verb"], ["func", "--he"], ["--he"]]
)
def test_shortened_flags(args: Sequence[str], capsys: CaptureFixture[str]) -> None:
    """Shortened flags would break when adding a parameter that starts the same."""

    def func(verbose: bool = False) -> None: ...

    with pytest.raises(SystemExit) as einfo:
        parse_func_args(func, args=args)

    assert einfo.value.code == 2
    assert "error: " in capsys.readouterr().err
