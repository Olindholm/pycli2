"""Tests what a CLI program prints, and the status it exits with."""

import pytest
from pytest import CaptureFixture

from pycli2 import run


def test_result_is_printed(capsys: CaptureFixture[str]) -> None:
    def add(a: int, b: int) -> int:
        return a + b

    with pytest.raises(SystemExit) as einfo:
        run(add, args=["add", "--a", "1", "--b", "2"])

    # The result is 3, but it must not be used as the exit status.
    assert einfo.value.code == 0
    assert capsys.readouterr().out == "3\n"


def test_none_is_not_printed(capsys: CaptureFixture[str]) -> None:
    def greet() -> None:
        print("Hello!")

    with pytest.raises(SystemExit) as einfo:
        run(greet, args=["greet"])

    assert einfo.value.code == 0
    assert capsys.readouterr().out == "Hello!\n"


@pytest.mark.parametrize("result", [0, False, "", []])
def test_falsy_result_is_printed(result: object, capsys: CaptureFixture[str]) -> None:
    def func() -> object:
        return result

    with pytest.raises(SystemExit) as einfo:
        run(func, args=["func"])

    assert einfo.value.code == 0
    assert capsys.readouterr().out == f"{result}\n"


@pytest.mark.parametrize("error", [ValueError("invalid"), SystemExit(3), SystemExit("failed")])
def test_exception_is_propagated(error: BaseException, capsys: CaptureFixture[str]) -> None:
    def func() -> int:
        raise error

    with pytest.raises(type(error)) as einfo:
        run(func, args=["func"])

    assert einfo.value is error
    assert capsys.readouterr().out == ""
