import re
from enum import Enum
from pathlib import Path
from typing import Annotated, Any, List, Literal, Optional  # noqa: UP035

import pytest
from pytest import CaptureFixture, MonkeyPatch
from typing_extensions import TypedDict

from pycli2.parser import Func, get_metavar, parse_func_args


class Color(Enum):
    RED = "red"
    BLUE = "blue"


class Point(TypedDict):
    x: int
    y: int


@pytest.fixture(autouse=True)
def plain_output(monkeypatch: MonkeyPatch) -> None:
    """Makes the output independent of the terminal."""
    monkeypatch.setenv("COLUMNS", "80")
    monkeypatch.setenv("NO_COLOR", "1")


def get_help(capsys: CaptureFixture[str], func: Func[Any], *args: str) -> str:
    with pytest.raises(SystemExit) as einfo:
        parse_func_args(func, args=[*args, "--help"], prog="myapp")

    assert einfo.value.code == 0
    return capsys.readouterr().out


@pytest.mark.parametrize(
    "annotation, metavar",
    [
        (str, "STR"),
        (Path, "PATH"),
        (Color, "COLOR"),
        (Any, "VALUE"),
        # Unions
        (int | None, "INT"),
        (Optional[int], "INT"),  # noqa: UP045
        (int | str | None, "INT|STR"),
        # Collections show the type of their items
        (list[str], "STR"),
        (List[str], "STR"),  # noqa: UP006
        (list[str] | None, "STR"),
        (list[int | str], "INT|STR"),
        (list[int] | set[int], "INT"),
        (tuple[int, ...], "INT"),
        (tuple[int, str], "INT|STR"),
        (list, "VALUE"),
        (dict, "KEY=VALUE"),
        (dict[str, int] | None, "KEY=VALUE"),
        (Point, "KEY=VALUE"),
        # Literals show their values, as entered in the CLI
        (Literal["red", "blue"], "{red,blue}"),
        # None as a value of the Literal itself, which is not the same as `Literal[...] | None`.
        (Literal["auto", 1, None], "{auto,1}"),  # noqa: PYI061
        (Literal[Color.RED], "{red}"),
        (list[Literal[1, 2]] | None, "{1,2}"),
        (Literal["auto"] | int, "{auto}|INT"),
        # Metadata is ignored
        (Annotated[int, "metadata"], "INT"),
        (list[Annotated[int, "metadata"]], "INT"),
    ],
)
def test_get_metavar(annotation: Any, metavar: str) -> None:
    assert get_metavar(annotation) == metavar


def test_help(capsys: CaptureFixture[str]) -> None:
    def show(name: str, tags: list[str] | None = None, n: int = 3) -> None:  # noqa: D417
        """Does things.

        Args:
            name: The name.
        """

    lines = get_help(capsys, show, "show").splitlines()

    assert lines[:4] == [
        "usage: myapp show [-h] --name STR [--tags STR [STR ...]] [--n INT]",
        "",
        "Does things.",
        "",
    ]
    assert lines[-3:] == [
        "  --name STR",
        "  --tags STR [STR ...]  (default: None)",
        "  --n INT               (default: 3)",
    ]


@pytest.mark.parametrize(
    "annotation, usage",
    [
        (frozenset[int], "--x INT [INT ...]"),
        (Annotated[list[int], "metadata"], "--x INT [INT ...]"),
        (Annotated[dict[str, int], "metadata"], "--x KEY=VALUE [KEY=VALUE ...]"),
    ],
)
def test_usage_shows_shape(annotation: Any, usage: str, capsys: CaptureFixture[str]) -> None:
    def func(x: Any) -> None: ...

    func.__annotations__["x"] = annotation

    assert get_help(capsys, func, "func").startswith(f"usage: myapp func [-h] {usage}\n")


def test_no_value(capsys: CaptureFixture[str]) -> None:
    def func(json: bool = False) -> None: ...

    lines = get_help(capsys, func, "func").splitlines()
    assert lines[0] == "usage: myapp func [-h] [--json | --no-json]"
    assert lines[-1] == "  --json, --no-json  (default: False)"


def test_description_keeps_line_breaks(capsys: CaptureFixture[str]) -> None:
    def func() -> None:
        """
        Does things.

        Examples:
            - one
            - two

        Args:
            None.
        """  # noqa: D212

    assert get_help(capsys, func, "func").startswith(
        "usage: myapp func [-h]\n\nDoes things.\n\nExamples:\n    - one\n    - two\n\noptions:\n"
    )
    # The list of functions shows the first line
    assert re.search(r"^    func +Does things\.$", get_help(capsys, func), re.MULTILINE)


@pytest.mark.parametrize("doc", ["Does 100% of %(things)s.", "Does 100% of %(prog)s."])
def test_format_characters(doc: str, capsys: CaptureFixture[str]) -> None:
    """Argparse formats help texts with %, which must not affect defaults and docstrings."""

    def func(a: str = "100%", b: str = "%(prog)s") -> None: ...

    func.__doc__ = doc

    help = get_help(capsys, func, "func")
    assert f"{doc}\n" in help
    assert "(default: 100%)\n" in help
    assert "(default: %(prog)s)\n" in help
    assert f"{doc}\n" in get_help(capsys, func)


def test_long_usage_with_spaces(capsys: CaptureFixture[str]) -> None:
    """Argparse can fail to wrap long usages, if there is unusual whitespace in placeholders."""

    def func(first: Literal["a  b"], second_long: str, third_long: str, fourth: str) -> None: ...

    help = get_help(capsys, func, "func")
    assert "--first STR" in help
    assert "\n" in help.split("\n\n")[0]


def test_no_docstring(capsys: CaptureFixture[str]) -> None:
    def func() -> None: ...

    assert get_help(capsys, func, "func").startswith("usage: myapp func [-h]\n\noptions:\n")
