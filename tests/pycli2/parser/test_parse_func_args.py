from collections.abc import Sequence
from copy import copy
from enum import Enum
from pathlib import Path
from typing import Annotated, Any, Dict, List, Literal, Optional, Union  # noqa: UP035

import pytest
from pydantic import AnyUrl, ValidationError
from pytest import CaptureFixture

from pycli2 import run
from pycli2.parser import parse_func_args


def test_simple() -> None:
    # Arrange
    def func(a: str, b: int, c: float) -> None: ...

    args = ["--a", "Hello", "--b", "2", "--c", "9.8"]

    # Act & Assert
    assert parse_func_args(func, args=["func", *args]) == (func, {"a": "Hello", "b": 2, "c": 9.8})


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
    assert parse_func_args(func, args=["func", *args]) == (func, vars)


def test_defaults() -> None:
    # Arrange
    def func(a: str = "Hello", b: int = 22) -> None: ...

    args = ["--a", "Override"]

    # Act & Assert
    assert parse_func_args(func, args=["func", *args]) == (func, {"a": "Override", "b": 22})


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
    assert parse_func_args(func, args=["func", *args]) == (func, vars)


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
    assert parse_func_args(func, args=["func", *args]) == (func, vars)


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
    assert parse_func_args(func, args=["func", *args]) == (func, vars)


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
    assert parse_func_args(func, args=["func", *args]) == (func, vars)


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
    assert parse_func_args(func, args=["func", *args]) == (func, vars)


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
    assert parse_func_args(func, args=["func", *args]) == (func, vars)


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
    assert parse_func_args(func, args=["func", *args]) == (func, vars)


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
    assert parse_func_args(func, args=["func", *args]) == (func, vars)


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
    def show(opts: dict[str, str]) -> dict[str, str]:
        return opts

    assert run(show, args=["show", "--opts", *values]) == expected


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
    assert parse_func_args(func, args=["func", "--x", *values]) == (func, {"x": expected})
    assert default == original
    assert parse_func_args(func, args=["func"]) == (func, {"x": original})


def test_default_is_validated() -> None:
    # Arrange
    def func(a: int = "invalid") -> None: ...  # type: ignore[assignment]

    # Act & Assert
    with pytest.raises(ValidationError):
        parse_func_args(func, args=["func"])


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
    assert parse_func_args(func, args=["func", *args]) == (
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
    _, kwargs = parse_func_args(func, args=["func", "--x", *values])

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
def test_literal_invalid(annotation: Any, value: str) -> None:
    # Arrange
    def func(x: Any) -> None: ...

    func.__annotations__["x"] = annotation

    # Act & Assert
    with pytest.raises(ValidationError):
        parse_func_args(func, args=["func", "--x", value])


def test_any() -> None:
    # Arrange
    def func(x: Any) -> None: ...

    # Act & Assert
    assert parse_func_args(func, args=["func", "--x", "1"]) == (func, {"x": "1"})


@pytest.mark.parametrize("args", [["--help"], ["paint", "--help"]])
def test_literal_help(args: list[str], capsys: CaptureFixture[str]) -> None:
    # Arrange
    def paint(color: Literal["red", "blue"], size: Literal[1, 2] | None = None) -> None: ...

    # Act & Assert
    with pytest.raises(SystemExit) as einfo:
        parse_func_args(paint, args=args)

    assert einfo.value.code == 0
    assert "paint" in capsys.readouterr().out
