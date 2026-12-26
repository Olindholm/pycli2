from __future__ import annotations

from collections.abc import Sequence
from typing import Any

import pytest

from pycli2.parser import parse_func_args


def scalar(a: str, b: int) -> None: ...


def scalar_default(b: int = 22) -> None: ...


def union(a: int | None = None) -> None: ...


def list_(names: list[str]) -> None: ...


def list_none(names: list[str] | None = None) -> None: ...


def dict_(ages: dict[str, int]) -> None: ...


@pytest.mark.parametrize(
    "func, args, kwargs",
    [
        (scalar, ["--a", "Hello", "--b", "2"], {"a": "Hello", "b": 2}),
        (scalar_default, [], {"b": 22}),
        (union, ["--a", "2"], {"a": 2}),
        (list_, ["--names", "Thor", "Odin"], {"names": ["Thor", "Odin"]}),
        (list_none, ["--names", "Thor", "Odin"], {"names": ["Thor", "Odin"]}),
        (dict_, ["--ages", "Thor=30", "Odin=99"], {"ages": {"Thor": 30, "Odin": 99}}),
    ],
)
def test_future_annotations(func: Any, args: Sequence[str], kwargs: dict[str, Any]) -> None:
    assert parse_func_args(func, args=[func.__name__, *args])[:2] == (func, kwargs)
