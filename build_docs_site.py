"""Build the documentation website, containing every released version.

GitHub Pages replaces the entire site on each deployment, so every version must be part of every
deployment. The site is thus always rebuilt from the documentation archives (docs-X.Y.Z.tar.gz)
attached to the GitHub releases.

See README.md for how the GitHub Pages limits are dealt with.
"""

import argparse
import json
import re
import shutil
import tarfile
import tempfile
from pathlib import Path

ARCHIVE_PATTERN = re.compile(r"docs-(\d+(?:\.\d+)*)\.tar\.gz")
LATEST = "latest"
SELECTOR_SCRIPT = Path(__file__).parent / "versions.js"

# All browsers in use support woff2. Other formats are only fallbacks.
LEGACY_FONT_SUFFIXES = {".eot", ".svg", ".ttf", ".woff"}

# GitHub Pages allows 1 GB. Fail with some margin, while the current site is still up.
MAX_SITE_BYTES = 800_000_000

INDEX_HTML = f"""\
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Redirecting to the latest documentation</title>
  <meta http-equiv="refresh" content="0; url={LATEST}/">
</head>
<body><a href="{LATEST}/">Latest documentation</a></body>
</html>
"""


def parse_version(archive: Path) -> tuple[int, ...]:
    """Parse the version from the name of a documentation archive.

    >>> parse_version(Path("docs-0.1.22.tar.gz"))
    (0, 1, 22)
    """
    match = ARCHIVE_PATTERN.fullmatch(archive.name)
    if match is None:
        raise ValueError(f"Not a documentation archive: {archive.name}")
    return tuple(int(part) for part in match[1].split("."))


def extract_html(archive: Path, target: Path) -> None:
    """Extract only the html directory of a documentation archive, as the target directory."""
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        with tarfile.open(archive) as tar:
            members = [m for m in tar.getmembers() if Path(m.name).parts[:1] == ("html",)]
            tar.extractall(tmp, members=members, filter="data")
        html = Path(tmp) / "html"
        if not (html / "index.html").is_file():
            raise ValueError(f"No html/index.html in {archive.name}")
        html.rename(target)


def strip_legacy_fonts(directory: Path) -> None:
    """Remove fonts for which there is a woff2 version."""
    # Only in fonts directories, since svg files elsewhere are images.
    for file in list(directory.glob("_static/**/fonts/**/*")):
        if file.suffix in LEGACY_FONT_SUFFIXES:
            file.unlink()


def add_selector(directory: Path) -> None:
    """Add the version selector to every page of a version."""
    for page in directory.rglob("*.html"):
        # One level up from the version directory, to the site root.
        root = "../" * len(page.relative_to(directory).parts)
        html = page.read_text(encoding="utf-8")
        head, end, rest = html.partition("</head>")
        if end:
            script = f'<script src="{root}{SELECTOR_SCRIPT.name}"></script>\n'
            page.write_text(head + script + end + rest, encoding="utf-8")


def get_size(directory: Path) -> int:
    """Get the total size of all files in a directory, in bytes."""
    return sum(file.stat().st_size for file in directory.rglob("*") if file.is_file())


def build_site(archives_dir: Path, site: Path, max_bytes: int = MAX_SITE_BYTES) -> list[str]:
    """Build the site from all archives in a directory.

    Returns:
        The names of the versions on the site, newest first.
    """
    archives = sorted(archives_dir.glob("docs-*.tar.gz"), key=parse_version, reverse=True)
    if not archives:
        # Deploying this would take down all existing documentation.
        raise ValueError(f"No documentation archives in {archives_dir}")

    site.mkdir(parents=True)
    versions = []
    for archive in archives:
        name = "v" + ".".join(str(part) for part in parse_version(archive))
        extract_html(archive, site / name)
        strip_legacy_fonts(site / name)
        add_selector(site / name)
        versions.append(name)

    shutil.copytree(site / versions[0], site / LATEST)
    shutil.copy(SELECTOR_SCRIPT, site)
    (site / "versions.json").write_text(json.dumps([LATEST, *versions]), encoding="utf-8")
    (site / "index.html").write_text(INDEX_HTML, encoding="utf-8")

    size = get_size(site)
    print(f"{len(versions)} versions, {size / 1e6:.1f} MB (max {max_bytes / 1e6:.0f} MB)")
    if size > max_bytes:
        raise ValueError(
            f"The site is too large: {size / 1e6:.1f} MB. "
            "See README.md on the github-pages branch for how to reduce it."
        )
    return versions


def main() -> None:
    """Run the command line interface."""
    parser = argparse.ArgumentParser(description="Build the documentation website.")
    parser.add_argument("archives", type=Path, help="directory with docs-X.Y.Z.tar.gz files")
    parser.add_argument("site", type=Path, help="directory to create the site in")
    args = parser.parse_args()
    build_site(args.archives, args.site)


if __name__ == "__main__":
    main()
