from collections.abc import Sequence
from typing import Annotated, Any

import pytest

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

    assert parse_func_args(func, args=["func", *args])[:2] == (func, {"dry_run": value})


@pytest.mark.parametrize("arg, value", [("--no-color", True), ("--no-no-color", False)])
def test_name_starting_with_no(arg: str, value: bool) -> None:
    def func(no_color: bool) -> None: ...

    assert parse_func_args(func, args=["func", arg])[:2] == (func, {"no_color": value})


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

    assert parse_func_args(func, args=["func"])[:2] == (func, {"json": default})
