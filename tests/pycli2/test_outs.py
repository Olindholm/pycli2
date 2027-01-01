"""Tests the flag that sets how the result is printed."""

import sys
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

import pytest
from pydantic import BaseModel
from pytest import CaptureFixture, MonkeyPatch

from pycli2 import run


@dataclass
class Hero:
    name: str
    home: Path


class Quest(BaseModel):
    title: str
    start: date


def run_status(*callables: Callable[..., Any], args: Sequence[str]) -> object:
    with pytest.raises(SystemExit) as einfo:
        run(*callables, args=args)

    return einfo.value.code


@pytest.mark.parametrize(
    "result, output",
    [
        (3, "3"),
        ("two\nlines", '"two\\nlines"'),
        (None, "null"),
        (float("nan"), "null"),
        ([], "[]"),
        ({"a": [1, 2.5, True]}, '{"a":[1,2.5,true]}'),
        ({1}, "[1]"),
        (Path("a.txt"), '"a.txt"'),
        (date(2026, 12, 26), '"2026-12-26"'),
        (Hero("Thor", Path("asgard")), '{"name":"Thor","home":"asgard"}'),
        ([Quest(title="Å", start=date(2026, 1, 2))], '[{"title":"Å","start":"2026-01-02"}]'),
    ],
)
def test_json_is_printed_on_single_line(
    result: object, output: str, capsys: CaptureFixture[str]
) -> None:
    def func() -> object:
        return result

    assert run_status(func, args=["--outs", "json", "func"]) == 0

    captured = capsys.readouterr()
    assert captured.out == f"{output}\n"
    assert captured.err == ""


def test_json_redirects_prints_to_stderr(capsys: CaptureFixture[str]) -> None:
    def greet() -> str:
        print("Hello!")
        return "done"

    assert run_status(greet, args=["--outs", "json", "greet"]) == 0

    captured = capsys.readouterr()
    assert captured.out == '"done"\n'
    assert captured.err == "Hello!\n"


def test_json_redirects_prints_of_generator(capsys: CaptureFixture[str]) -> None:
    def count() -> Iterator[int]:
        print("Counting")
        yield 1
        yield 2

    assert run_status(count, args=["--outs", "json", "count"]) == 0

    captured = capsys.readouterr()
    assert captured.out == "[1,2]\n"
    assert captured.err == "Counting\n"


@pytest.mark.parametrize("error", [ValueError("invalid"), SystemExit(3)])
def test_json_is_not_printed_if_function_raises(
    error: BaseException, capsys: CaptureFixture[str]
) -> None:
    def func() -> int:
        print("printed")
        raise error

    stdout = sys.stdout
    with pytest.raises(type(error)) as einfo:
        run(func, args=["--outs", "json", "func"])

    assert einfo.value is error
    assert sys.stdout is stdout
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == "printed\n"


@pytest.mark.parametrize("result", [object(), b"\xff", [1, object()]])
def test_result_that_cannot_be_encoded(result: object, capsys: CaptureFixture[str]) -> None:
    def func() -> object:
        print("printed")
        return result

    assert run_status(func, args=["--outs", "json", "func"]) == 1

    captured = capsys.readouterr()
    assert captured.out == ""
    printed, error = captured.err.splitlines()
    assert printed == "printed"
    assert error.startswith("error: func completed, but its result could not be encoded as JSON: ")


@pytest.mark.parametrize("flags", [[], ["--outs", "text"]])
def test_text_is_default(flags: list[str], capsys: CaptureFixture[str]) -> None:
    def func(value: str | None = None) -> str | None:
        print("printed")
        return value

    assert run_status(func, args=[*flags, "func", "--value", "a"]) == 0
    captured = capsys.readouterr()
    assert captured.out == "printed\na\n"
    assert captured.err == ""

    assert run_status(func, args=[*flags, "func"]) == 0
    assert capsys.readouterr().out == "printed\n"


@pytest.mark.parametrize(
    "args, error",
    [
        (["--outs", "json", "--outs", "json", "func"], "argument --outs: cannot be repeated"),
        (["--outs", "json", "--outs=text", "func"], "argument --outs: cannot be repeated"),
        (["--outs", "yaml", "func"], "argument --outs: invalid choice: 'yaml'"),
        (["func", "--outs", "json"], "unrecognized arguments: --outs json"),
    ],
)
def test_usage_errors(args: list[str], error: str, capsys: CaptureFixture[str]) -> None:
    def func() -> None:
        print("printed")

    assert run_status(func, args=args) == 2

    captured = capsys.readouterr()
    assert captured.out == ""
    assert f"error: {error}" in captured.err


def test_flag_is_in_help(capsys: CaptureFixture[str], monkeypatch: MonkeyPatch) -> None:
    # Makes the output independent of the terminal.
    monkeypatch.setenv("COLUMNS", "80")
    monkeypatch.setenv("NO_COLOR", "1")

    def func() -> None: ...

    assert run_status(func, args=["--help"]) == 0
    assert "\n  --outs {text,json} " in capsys.readouterr().out


@pytest.mark.parametrize(
    "args, output",
    [
        (["func"], "default\n"),
        (["func", "--outs", "a"], "a\n"),
        (["--outs", "json", "func"], '"default"\n'),
        (["--outs", "json", "func", "--outs", "a"], '"a"\n'),
        (["--outs", "text", "func", "--outs", "json"], "json\n"),
    ],
)
def test_function_can_have_parameter_with_same_name(
    args: list[str], output: str, capsys: CaptureFixture[str]
) -> None:
    def func(outs: str = "default") -> str:
        return outs

    assert run_status(func, args=args) == 0
    assert capsys.readouterr().out == output
