import sys

import pycli2


def divide(a: int, b: int) -> float:
    """Divides a by b."""
    if b == 0:
        print("Cannot divide by zero!", file=sys.stderr)
        sys.exit(3)

    return a / b


if __name__ == "__main__":
    pycli2.run(divide)
