import pycli2


def square(x: int) -> int:
    """Squares x."""
    return x * x


if __name__ == "__main__":
    pycli2.run(square, version="1.2.3")
