"""Tests the flags that set how much is logged."""

import logging
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from typing import Any

import pytest
from pytest import CaptureFixture, MonkeyPatch

from pycli2 import run


@contextmanager
def fresh_logging() -> Iterator[logging.Logger]:
    """Gives the root logger its initial state, and restores it afterwards.

    This cannot be a fixture, as pytest adds its own handlers after fixtures are set up.
    """
    root = logging.getLogger()
    level, handlers = root.level, root.handlers
    root.handlers = []
    root.setLevel(logging.WARNING)
    try:
        yield root
    finally:
        root.handlers = handlers
        root.setLevel(level)


def run_status(*callables: Callable[..., Any], args: Sequence[str]) -> object:
    with pytest.raises(SystemExit) as einfo:
        run(*callables, args=args)

    return einfo.value.code


def work() -> str:
    print("printed")
    logger = logging.getLogger("work")
    for level in ("debug", "info", "warning", "error", "critical"):
        getattr(logger, level)(level)

    return "result"


@pytest.mark.parametrize(
    "flag, logged",
    [
        ("-qq", ["critical"]),
        ("-q", ["error", "critical"]),
        ("--quiet", ["error", "critical"]),
        ("-v", ["info", "warning", "error", "critical"]),
        ("--verbose", ["info", "warning", "error", "critical"]),
        ("-vv", ["debug", "info", "warning", "error", "critical"]),
    ],
)
def test_flag_sets_level(flag: str, logged: list[str], capsys: CaptureFixture[str]) -> None:
    with fresh_logging():
        assert run_status(work, args=[flag, "work"]) == 0

    captured = capsys.readouterr()
    assert captured.out == "printed\nresult\n"
    assert captured.err.splitlines() == logged


@pytest.mark.parametrize(
    "flags",
    [
        ["-vvv"],
        ["-qqq"],
        ["-vq"],
        ["-v", "-v"],
        ["-vv", "-vv"],
        ["-v", "--verbose"],
        ["--quiet", "--quiet"],
        ["-v", "-vv"],
        ["-q", "-qq"],
        ["-q", "-v"],
        ["--verbose", "--quiet"],
    ],
)
def test_at_most_one_flag(flags: list[str], capsys: CaptureFixture[str]) -> None:
    with fresh_logging():
        assert run_status(work, args=[*flags, "work"]) == 2

    captured = capsys.readouterr()
    assert captured.out == ""
    assert "error: argument -" in captured.err


def test_logging_is_untouched_without_flag() -> None:
    def greet() -> None: ...

    with fresh_logging() as root:
        assert run_status(greet, args=["greet"]) == 0
        assert root.level == logging.WARNING
        assert root.handlers == []


@pytest.mark.parametrize(
    "args, output",
    [
        (["work"], "app warning\napp error\napp critical\n"),
        (["-qq", "work"], "app critical\n"),
    ],
)
def test_existing_handler_is_kept(
    args: list[str], output: str, capsys: CaptureFixture[str]
) -> None:
    with fresh_logging():
        logging.basicConfig(format="app %(message)s")
        assert run_status(work, args=args) == 0

    assert capsys.readouterr().err == output


def test_function_can_configure_logging(capsys: CaptureFixture[str]) -> None:
    def func(opts: dict[str, str]) -> None:
        logging.basicConfig(format="app %(message)s", level="INFO")
        logging.getLogger("func").info("info")

    with fresh_logging():
        # Not even PyCLI2's own warning about the repeated key may configure logging first.
        assert run_status(func, args=["func", "--opts", "a=1", "a=2"]) == 0

    warning, info = capsys.readouterr().err.splitlines()
    assert warning == "Mapping key a was provided more than once. Last value will be used."
    assert info == "app info"


@pytest.mark.parametrize("flags, warns", [([], True), (["-q"], False)])
def test_level_applies_to_parsing(
    flags: list[str], warns: bool, capsys: CaptureFixture[str]
) -> None:
    def show(opts: dict[str, str]) -> None: ...

    with fresh_logging():
        assert run_status(show, args=[*flags, "show", "--opts", "a=1", "a=2"]) == 0

    assert ("Mapping key a was provided more than once" in capsys.readouterr().err) == warns


def test_flags_are_in_help(capsys: CaptureFixture[str], monkeypatch: MonkeyPatch) -> None:
    # Makes the output independent of the terminal.
    monkeypatch.setenv("COLUMNS", "80")
    monkeypatch.setenv("NO_COLOR", "1")

    assert run_status(work, args=["--help"]) == 0

    output = capsys.readouterr().out
    assert "[-qq | -q | -v | -vv]" in output
    for line in ("-qq", "-q, --quiet", "-v, --verbose", "-vv"):
        assert f"\n  {line} " in output


@pytest.mark.parametrize("flag", ["-qq", "-q", "--quiet", "-v", "--verbose", "-vv"])
def test_flag_is_only_accepted_before_function(flag: str, capsys: CaptureFixture[str]) -> None:
    assert run_status(work, args=["work", flag]) == 2
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize(
    "args, output",
    [
        (["func"], "False 1\n"),
        (["func", "--verbose", "--quiet", "2"], "True 2\n"),
        (["--verbose", "func"], "info\nFalse 1\n"),
        (["--verbose", "func", "--verbose", "--quiet", "2"], "info\nTrue 2\n"),
        (["--quiet", "func", "--no-verbose", "--quiet", "2"], "False 2\n"),
    ],
)
def test_function_can_have_parameters_with_same_names(
    args: list[str], output: str, capsys: CaptureFixture[str]
) -> None:
    def func(verbose: bool = False, quiet: int = 1) -> str:
        logging.getLogger("func").info("info")
        return f"{verbose} {quiet}"

    with fresh_logging():
        assert run_status(func, args=args) == 0

    captured = capsys.readouterr()
    assert captured.err + captured.out == output


def test_flag_can_be_combined_with_version(capsys: CaptureFixture[str]) -> None:
    with fresh_logging(), pytest.raises(SystemExit) as einfo:
        run(work, args=["-v", "--version"], version="1.2.3")

    assert einfo.value.code == 0
    assert capsys.readouterr().out == "1.2.3\n"
