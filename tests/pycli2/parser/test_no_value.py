from collections.abc import Sequence
from typing import Annotated, Any

import pytest
from pytest import CaptureFixture, MonkeyPatch

from pycli2.parser import parse_func_args


@pytest.mark.parametrize("annotation", [bool, bool | None, Annotated[bool, "metadata"]])
@pytest.mark.parametrize(
    "args, value",
    [
        (["--dry-run"], True),
        (["--no-dry-run"], False),
        # The last one is used, as when repeating a single value
        (["--dry-run", "--no-dry-run"], False),
        (["--no-dry-run", "--dry-run"], True),
    ],
)
def test_flag_gives_value(annotation: Any, args: Sequence[str], value: bool) -> None:
    def func(dry_run: Any) -> None: ...

    func.__annotations__["dry_run"] = annotation

    assert parse_func_args(func, args=["func", *args]) == (func, {"dry_run": value})


@pytest.mark.parametrize("arg, value", [("--no-color", True), ("--no-no-color", False)])
def test_name_starting_with_no(arg: str, value: bool) -> None:
    def func(no_color: bool) -> None: ...

    assert parse_func_args(func, args=["func", arg]) == (func, {"no_color": value})


def test_negated_flag_clash() -> None:
    """Clashing flags must give an error on start, even if another function is selected."""

    def other() -> None: ...

    def before(json: bool, no_json: str) -> None: ...

    def after(no_json: bool, json: bool) -> None: ...

    for func in (before, after):
        with pytest.raises(ValueError) as einfo:
            parse_func_args(other, func, args=["other"])

        assert str(einfo.value) == (
            f"Function {func.__name__} cannot have both parameters json and no_json, "
            "as --no-json is the negated flag of json!"
        )


@pytest.mark.parametrize("default", [True, False, None])
def test_default(default: bool | None) -> None:
    def func(json: bool | None = default) -> None: ...

    assert parse_func_args(func, args=["func"]) == (func, {"json": default})


def test_help(capsys: CaptureFixture[str], monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setenv("COLUMNS", "80")
    monkeypatch.setenv("NO_COLOR", "1")

    def func(json: bool = False) -> None: ...

    with pytest.raises(SystemExit):
        parse_func_args(func, args=["func", "--help"], prog="myapp")

    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == "usage: myapp func [-h] [--json | --no-json]"
    assert lines[-1] == "  --json, --no-json  (default: False)"
