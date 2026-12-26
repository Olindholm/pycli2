import pycli2


def show(details: dict[str, str]) -> None:
    """Shows all details."""
    for key, value in details.items():
        print(f"{key} is {value}")


if __name__ == "__main__":
    pycli2.run(show)
