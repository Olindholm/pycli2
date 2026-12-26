"""Tests that the documentation matches the code, using the documentation itself as input."""

import csv
import os
import re
import runpy
import shlex
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path
from typing import Any

import pytest

from pycli2.parser import parse_func_args

ROOT_DIR = Path(__file__).parents[1]
DOCS_DIR = ROOT_DIR / "docs"
README = ROOT_DIR / "README.md"
CHANGELOG = ROOT_DIR / "CHANGELOG.md"
VERSION_FILE = ROOT_DIR / "version.txt"

CONSOLE_BLOCKS = {
    ".md": re.compile(r"^```console\n(.*?)^```$", re.MULTILINE | re.DOTALL),
    ".rst": re.compile(r"^\.\. code-block:: console\n\n((?:[ ]+.*\n|\n)+)", re.MULTILINE),
}
"""Console blocks in the documentation, by file extension."""

USAGE_ERROR = "*usage error*"
"""Result in the tables for arguments that are not accepted."""

TABLE_IMPORTS = """
from collections.abc import *
from datetime import *
from decimal import *
from pathlib import *
from typing import *
from uuid import *
from pydantic import *
"""


def get_table_rows() -> list[Any]:
    """Returns the annotation, arguments, and result of each row in the tables."""
    params: list[Any] = []
    for path in sorted((DOCS_DIR / "tables").glob("*.csv")):
        with path.open(encoding="utf-8", newline="") as file:
            for row in csv.DictReader(file):
                cells = [cell.strip("`") for cell in row.values()]
                params.append(pytest.param(*cells, id=f"{path.stem}: {cells[0]}, {cells[1]}"))

    assert params
    return params


@pytest.fixture(scope="module")
def table_namespace() -> dict[str, Any]:
    """Names that the tables can use, including the enums shown in the documentation."""
    namespace = runpy.run_path(str(DOCS_DIR / "examples" / "paint.py"))
    exec(TABLE_IMPORTS, namespace)
    return namespace


@pytest.mark.parametrize("annotation, args, result", get_table_rows())
def test_table_row(
    annotation: str, args: str, result: str, table_namespace: dict[str, Any]
) -> None:
    """The arguments in each table row must give the documented result."""

    def func(x: Any) -> None: ...

    func.__annotations__["x"] = eval(annotation, table_namespace)
    cliargs = ["func", *shlex.split(args)]

    if result == USAGE_ERROR:
        with pytest.raises(SystemExit) as einfo:
            parse_func_args(func, args=cliargs)
        assert einfo.value.code == 2
        return

    _, kwargs, _ = parse_func_args(func, args=cliargs)
    # Equal values can have different types, such as 1, 1.0, and True.
    assert repr(kwargs["x"]) == repr(eval(result, table_namespace))


def get_console_examples() -> list[Any]:
    """Returns each ``$ python ...`` command in the documentation, and its documented output."""
    params: list[Any] = []
    for path in [README, *sorted(DOCS_DIR.glob("*.rst"))]:
        for block in CONSOLE_BLOCKS[path.suffix].findall(path.read_text(encoding="utf-8")):
            for example in re.split(r"^\$ ", textwrap.dedent(block), flags=re.MULTILINE)[1:]:
                command, output = example.split("\n", 1)
                if command.startswith("python "):
                    params.append(pytest.param(command, output, id=f"{path.name}: {command}"))

    assert params
    return params


@pytest.fixture(scope="module")
def examples_dir(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Directory with all example files, including the greet.py that is written in the README."""
    path = tmp_path_factory.mktemp("docs") / "examples"
    shutil.copytree(DOCS_DIR / "examples", path)

    (greet,) = re.findall(
        r"^```python\n(.*?)^```$", README.read_text(encoding="utf-8"), re.MULTILINE | re.DOTALL
    )
    (path / "greet.py").write_text(greet, encoding="utf-8")
    return path


@pytest.mark.parametrize("command, output", get_console_examples())
def test_console_example(command: str, output: str, examples_dir: Path) -> None:
    """Running each command in the documentation must give the documented output."""
    result = subprocess.run(
        [sys.executable, *shlex.split(command)[1:]],
        cwd=examples_dir,
        # Argparse wraps its messages to the width of the terminal.
        env={**os.environ, "PYTHONPATH": str(ROOT_DIR / "src"), "COLUMNS": "80", "NO_COLOR": "1"},
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )

    assert result.stdout.rstrip() == output.rstrip()


def test_changelog_has_current_major_version() -> None:
    """Changing version.txt releases a new major version, which must be in the changelog."""
    version = VERSION_FILE.read_text(encoding="utf-8").strip()
    headings = re.findall(r"^## (.+)$", CHANGELOG.read_text(encoding="utf-8"), re.MULTILINE)
    assert f"v{version}" in headings


def test_adr_numbers_are_unique() -> None:
    """Git merges branches that add different ADRs with the same number without a conflict."""
    names = sorted(path.name for path in (DOCS_DIR / "adr").iterdir())
    assert [name for name in names if not re.fullmatch(r"\d{4}-.+\.md", name)] == []

    numbers = [name[:4] for name in names]
    assert [name for name in names if numbers.count(name[:4]) > 1] == []
