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


@pytest.mark.parametrize(
    "version",
    [
        "1.2.3",
        "",
        # Argparse would otherwise wrap and format the text.
        "myapp  1.2.3\n\n  " + "long " * 50,
        "%(prog)s 100%",
    ],
)
def test_version_is_printed_exactly(version: str, capsys: CaptureFixture[str]) -> None:
    def greet() -> None:
        print("Hello!")

    # No function is selected.
    with pytest.raises(SystemExit) as einfo:
        run(greet, args=["--version"], version=version)

    assert einfo.value.code == 0
    captured = capsys.readouterr()
    assert captured.out == f"{version}\n"
    assert captured.err == ""


def test_version_is_in_help(capsys: CaptureFixture[str]) -> None:
    def greet() -> None: ...

    with pytest.raises(SystemExit):
        run(greet, args=["--help"], version="1.2.3")

    assert "--version" in capsys.readouterr().out


def test_version_flag_does_not_exist_by_default(capsys: CaptureFixture[str]) -> None:
    def greet() -> None: ...

    with pytest.raises(SystemExit) as einfo:
        run(greet, args=["--version"])
    assert einfo.value.code == 2

    capsys.readouterr()
    with pytest.raises(SystemExit):
        run(greet, args=["--help"])
    assert "--version" not in capsys.readouterr().out


def test_version_is_only_accepted_before_function(capsys: CaptureFixture[str]) -> None:
    def greet() -> None: ...

    with pytest.raises(SystemExit) as einfo:
        run(greet, args=["greet", "--version"], version="1.2.3")

    assert einfo.value.code == 2
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize("version", [None, "1.2.3"])
@pytest.mark.parametrize("args, output", [([], "latest\n"), (["--version", "4.5.6"], "4.5.6\n")])
def test_function_can_have_version_parameter(
    version: str | None, args: list[str], output: str, capsys: CaptureFixture[str]
) -> None:
    def install(version: str = "latest") -> str:
        return version

    with pytest.raises(SystemExit) as einfo:
        run(install, args=["install", *args], version=version)

    assert einfo.value.code == 0
    assert capsys.readouterr().out == output
