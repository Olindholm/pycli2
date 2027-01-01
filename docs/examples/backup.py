import logging

import pycli2

logger = logging.getLogger(__name__)


def backup(file: str) -> None:
    """Backs up the file."""
    logger.info(f"Copying {file}")
    logger.warning(f"{file} is empty")


if __name__ == "__main__":
    logging.basicConfig(format="[%(levelname)s] %(message)s")
    pycli2.run(backup)
