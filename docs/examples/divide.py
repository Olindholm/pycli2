import logging
import sys

import pycli2


def divide(a: int, b: int) -> float:
    """Divides a by b."""
    if b == 0:
        logging.error("Cannot divide by zero!")
        sys.exit(3)

    return a / b


if __name__ == "__main__":
    pycli2.run(divide)
