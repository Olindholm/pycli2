import pycli2


def shoutout(names: list[str] | None = None) -> None:
    """Prints a shoutout to all names (default: Thor and Odin)."""
    if names is None:
        names = ["Thor", "Odin"]

    print(f"Shoutout to {', '.join(names)}!")


if __name__ == "__main__":
    pycli2.run(shoutout)
