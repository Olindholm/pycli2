import logging
from dataclasses import dataclass
from pathlib import Path

import pycli2


@dataclass
class FileInfo:
    name: str
    tags: set[str]


def inspect(path: Path) -> FileInfo:
    """Inspects a file."""
    logging.info(f"Inspecting {path}")
    return FileInfo(path.name, {"text"})


if __name__ == "__main__":
    pycli2.run(inspect)
