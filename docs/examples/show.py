import pycli2


def show(details: dict[str, str]) -> str:
    """Shows all details."""
    return "\n".join(f"{key} is {value}" for key, value in details.items())


if __name__ == "__main__":
    pycli2.run(show)
