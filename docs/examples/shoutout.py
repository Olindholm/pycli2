import pycli2


def shoutout(names: list[str] | None = None) -> str:
    """Gives a shoutout to all names (default: Thor and Odin)."""
    if names is None:
        names = ["Thor", "Odin"]

    return f"Shoutout to {', '.join(names)}!"


if __name__ == "__main__":
    pycli2.run(shoutout)
