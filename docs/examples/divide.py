import logging
import sys

import pycli2

logger = logging.getLogger(__name__)


def divide(a: int, b: int) -> float:
    """Divides a by b."""
    if b == 0:
        logger.error("Cannot divide by zero!")
        sys.exit(3)

    return a / b


if __name__ == "__main__":
    pycli2.run(divide)
