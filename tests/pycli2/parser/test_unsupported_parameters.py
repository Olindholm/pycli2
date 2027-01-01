from typing import Annotated, Any, NewType, TypeVar

import pytest
from pydantic import Field

from pycli2.parser import parse_func_args

UserId = NewType("UserId", int)
T = TypeVar("T")


class Unsupported: ...


InvalidPattern = Annotated[str, Field(pattern="(")]


def supported(a: int) -> None: ...


def mixed_shapes(bad_param: str | list[str]) -> None: ...


def new_type(bad_param: UserId) -> None: ...


def new_type_none(bad_param: UserId | None = None) -> None: ...


def new_type_list(bad_param: list[UserId]) -> None: ...


def type_var(bad_param: T) -> None: ...  # noqa: UP047


def unannotated(bad_param) -> None: ...  # type: ignore[no-untyped-def]


def unannotated_default(bad_param=1) -> None: ...  # type: ignore[no-untyped-def]


def var_positional(*bad_param: int) -> None: ...


def var_keyword(**bad_param: int) -> None: ...


def var_positional_unannotated(*bad_param) -> None: ...  # type: ignore[no-untyped-def]


def positional_only(bad_param: int, /) -> None: ...


def custom_class(bad_param: Unsupported) -> None: ...


def custom_class_list(bad_param: list[Unsupported]) -> None: ...


def invalid_pattern(bad_param: InvalidPattern) -> None: ...


@pytest.mark.parametrize(
    "func, reason",
    [
        (mixed_shapes, "its type mixes single value and multiple values"),
        (new_type, f"{UserId!r} is not a class"),
        (new_type_none, f"{UserId!r} is not a class"),
        (new_type_list, f"{UserId!r} is not a class"),
        (type_var, "~T is not a class"),
        (unannotated, "it has no type annotation"),
        (unannotated_default, "it has no type annotation"),
        (var_positional, "variadic positional parameters are not supported"),
        (var_keyword, "variadic keyword parameters are not supported"),
        (var_positional_unannotated, "variadic positional parameters are not supported"),
        (positional_only, "positional-only parameters are not supported"),
        (custom_class, f"Pydantic cannot validate {Unsupported!r}"),
        (custom_class_list, f"Pydantic cannot validate {list[Unsupported]!r}"),
        (invalid_pattern, f"Pydantic cannot validate {InvalidPattern!r}"),
    ],
)
def test_unsupported_parameter(func: Any, reason: str) -> None:
    """Unsupported parameters must give an error on start, even if another function is selected."""
    with pytest.raises(TypeError) as einfo:
        parse_func_args(supported, func, args=["supported", "--a", "1"])

    name = func.__name__
    assert str(einfo.value) == f"Function {name} has an unsupported parameter bad_param: {reason}!"
