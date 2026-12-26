import random
from typing import Annotated

from pydantic import Field

import pycli2


def roll(sides: Annotated[int, Field(gt=0)] = 6, count: int = 1) -> None:
    """Rolls dice, and prints the results."""
    for _ in range(count):
        print(f"You roll a {random.randint(1, sides)}!")


if __name__ == "__main__":
    pycli2.run(roll)
