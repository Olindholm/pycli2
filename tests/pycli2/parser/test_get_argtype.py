from collections.abc import Set as AbstractSet
from types import NoneType

import pytest

from pycli2.parser import ArgType, MapAction, get_argtype

SINGLE_ARG = None, None
SEQUNCEISH_ARG = "extend", "+"
MAPISH_ARG = MapAction, "+"


@pytest.mark.parametrize(
    "types, argtype",
    [
        # Base types
        ((str,), SINGLE_ARG),
        ((int,), SINGLE_ARG),
        ((bool,), SINGLE_ARG),
        ((float,), SINGLE_ARG),
        ((bytes,), SINGLE_ARG),
        # Unions
        ((str, int, NoneType), SINGLE_ARG),
        # Tuples
        ((tuple,), SEQUNCEISH_ARG),
        ((tuple, NoneType), SEQUNCEISH_ARG),
        # Lists
        ((list,), SEQUNCEISH_ARG),
        ((list, NoneType), SEQUNCEISH_ARG),
        # Sets
        ((set,), SEQUNCEISH_ARG),
        ((set, NoneType), SEQUNCEISH_ARG),
        ((frozenset,), SEQUNCEISH_ARG),
        ((frozenset, NoneType), SEQUNCEISH_ARG),
        ((AbstractSet,), SEQUNCEISH_ARG),
        # Dicts
        ((dict,), MAPISH_ARG),
        ((dict, NoneType), MAPISH_ARG),
    ],
)
def test_correct_return(types: tuple[type, ...], argtype: ArgType) -> None:
    assert get_argtype(types) == argtype


@pytest.mark.parametrize(
    "types, shapes",
    [
        ((str, list), "single value and multiple values"),
        ((list, str, NoneType), "single value and multiple values"),
        ((int, dict), "single value and key-value pairs"),
        ((list, dict), "multiple values and key-value pairs"),
        ((str, list, dict), "single value, multiple values and key-value pairs"),
    ],
)
def test_mixed_shapes(types: tuple[type, ...], shapes: str) -> None:
    with pytest.raises(TypeError, match=f"^its type mixes {shapes}$"):
        get_argtype(types)
