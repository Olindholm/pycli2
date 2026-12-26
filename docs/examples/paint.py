from enum import Enum
from typing import Literal

import pycli2


class Finish(Enum):
    MATTE = "matte"
    GLOSSY = "high-gloss"


def paint(
    color: Literal["red", "blue"],
    coats: Literal[1, 2] = 1,
    finish: Finish = Finish.MATTE,
) -> None:
    """Paints the wall."""
    print(f"Painted {coats} coats of {color}, with finish {finish.name}.")


if __name__ == "__main__":
    pycli2.run(paint)
