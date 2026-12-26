import random
from typing import Annotated

from pydantic import Field

import pycli2


def roll(sides: Annotated[int, Field(gt=0)] = 6, count: int = 1) -> list[int]:
    """Rolls dice."""
    return [random.randint(1, sides) for _ in range(count)]


if __name__ == "__main__":
    pycli2.run(roll)
