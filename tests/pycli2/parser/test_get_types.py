from types import NoneType
from typing import Annotated, Any, Dict, List, Literal, Optional, Set, Tuple, Union  # noqa: UP035

import pytest

from pycli2.parser import get_types


@pytest.mark.parametrize(
    "annotation, types",
    [
        # Base types
        (str, (str,)),
        (int, (int,)),
        (bool, (bool,)),
        (float, (float,)),
        # Unions
        (str | int | None, (str, int, NoneType)),
        # Tuples
        (tuple, (tuple,)),
        (tuple[str | int], (tuple,)),
        (tuple[str | int] | None, (tuple, NoneType)),
        # Lists
        (list, (list,)),
        (list[str | int], (list,)),
        (list[str | int] | None, (list, NoneType)),
        # Sets
        (set, (set,)),
        (set[str | int], (set,)),
        (set[str | int] | None, (set, NoneType)),
        # Dicts
        (dict, (dict,)),
        (dict[str, int], (dict,)),
        (dict[str, int] | None, (dict, NoneType)),
        # Literals
        (Literal["red", "blue"], (str,)),
        (Literal["red"] | None, (str, NoneType)),
        # None as a value of the Literal itself, which is not the same as `Literal[...] | None`.
        (Literal["auto", 1, 2, None], (str, int, NoneType)),  # noqa: PYI061
        (list[Literal["red", "blue"]], (list,)),
        # Any
        (Any, (Any,)),
        # Annotated
        (Annotated[int, "metadata"], (int,)),
        (Annotated[list[int], "metadata"], (list,)),
        (Annotated[list[int], "metadata"] | None, (list, NoneType)),
        (Annotated[dict[str, int] | None, "metadata"], (dict, NoneType)),
        # Typing generics
        #
        # Users may still annotate with the older typing forms. At runtime these are instances of
        # other classes than their built-in equivalents (e.g. List[str] is not a GenericAlias like
        # list[str]), so the cases above do not cover them.
        #
        # Ruff's UP rules want these rewritten to the built-in forms, which would turn them into
        # duplicates of the cases above. Hence the noqa comments.
        (Optional[int], (int, NoneType)),  # noqa: UP045
        (Union[int, str], (int, str)),  # noqa: UP007
        (Optional[list[str]], (list, NoneType)),  # noqa: UP045
        (Union[List[str], Dict[str, int], None], (list, dict, NoneType)),  # noqa: UP006, UP007
        (Tuple[str, ...], (tuple,)),  # noqa: UP006
        (List, (list,)),  # noqa: UP006
        (List[str], (list,)),  # noqa: UP006
        (Optional[List[str]], (list, NoneType)),  # noqa: UP006, UP045
        (Set[str], (set,)),  # noqa: UP006
        (Dict[str, int], (dict,)),  # noqa: UP006
    ],
)
def test_correct_return(annotation: type, types: tuple[type, ...]) -> None:
    assert get_types(annotation) == types
