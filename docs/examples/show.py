import pycli2


def show(options: dict[str, str]) -> None:
    """Shows all options."""
    for key, value in options.items():
        print(f"{key} is {value}")


if __name__ == "__main__":
    pycli2.run(show)
