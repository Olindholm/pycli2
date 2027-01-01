import random

from .app import run


def message(message: str, recipient: str | None = None) -> str:
    """Writes a message to the recipient."""
    recipient = recipient or "everyone"
    return f"Message for {recipient}: {message}!"


def shoutout(names: list[str] | None = None) -> str:
    """Gives a shoutout to all names."""
    if not names:
        s = "all my homies"
    elif len(names) == 1:
        (s,) = names
    else:
        s = ", ".join(names[:-1]) + f", and {names[-1]}"

    return f"Shoutout to {s}!"


def roll(sides: int = 6) -> str:
    """Rolls a dice."""
    if sides <= 0:
        raise ValueError("The sides of the dice must be greater than zero.")

    r = random.randint(1, sides)
    return f"You roll a {r}!"


if __name__ == "__main__":
    run(
        message,
        shoutout,
        roll,
        prog="pycli2",
        description="Welcome to the PyCLI2 demo example! Select a function to try out!",
    )
