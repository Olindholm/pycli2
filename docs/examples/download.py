import logging

import pycli2


def download(file: str) -> None:
    """Downloads the file."""
    logging.info(f"Downloading {file}")
    logging.warning(f"{file} already exists")


if __name__ == "__main__":
    pycli2.run(download)
