import logging

import pycli2

logger = logging.getLogger(__name__)


def download(file: str) -> None:
    """Downloads the file."""
    logger.info(f"Downloading {file}")
    logger.warning(f"{file} already exists")


if __name__ == "__main__":
    pycli2.run(download)
