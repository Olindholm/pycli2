import json
import tarfile
from pathlib import Path

import pytest

from build_docs_site import build_site

PAGE = "<html><head></head><body>{}</body></html>"


def make_archive(directory: Path, version: str) -> None:
    source = directory / version
    files = {
        "html/index.html": PAGE.format(version),
        "html/_api/example.html": PAGE.format(version),
        "html/_static/css/fonts/font.woff2": "font",
        "html/_static/css/fonts/font.woff": "font",
        "html/_static/fonts/Lato/font.ttf": "font",
        "html/_images/diagram.svg": "image",
        "doctrees/index.doctree": "cache",
    }
    for name, content in files.items():
        file = source / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(content)
    with tarfile.open(directory / f"docs-{version}.tar.gz", "w:gz") as tar:
        tar.add(source / "html", "html")
        tar.add(source / "doctrees", "doctrees")


@pytest.fixture
def site(tmp_path: Path) -> Path:
    for version in ["0.1.9", "0.1.10", "0.1.2"]:
        make_archive(tmp_path, version)
    site = tmp_path / "site"
    build_site(tmp_path, site)
    return site


def test_versions_are_sorted_numerically(site: Path) -> None:
    versions = json.loads((site / "versions.json").read_text())
    assert versions == ["latest", "v0.1.10", "v0.1.9", "v0.1.2"]


def test_latest_is_the_newest_version(site: Path) -> None:
    assert "0.1.10" in (site / "latest/index.html").read_text()
    assert "0.1.2" in (site / "v0.1.2/index.html").read_text()


def test_selector_path_follows_page_depth(site: Path) -> None:
    assert 'src="../versions.js"' in (site / "v0.1.2/index.html").read_text()
    assert 'src="../../versions.js"' in (site / "v0.1.2/_api/example.html").read_text()
    assert (site / "versions.js").is_file()


def test_only_needed_files_are_kept(site: Path) -> None:
    version = site / "v0.1.2"
    assert (version / "_static/css/fonts/font.woff2").exists()
    assert (version / "_images/diagram.svg").exists()
    assert not (version / "_static/css/fonts/font.woff").exists()
    assert not (version / "_static/fonts/Lato/font.ttf").exists()
    assert not (version / "doctrees").exists()


def test_no_archives_fails(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="No documentation archives"):
        build_site(tmp_path, tmp_path / "site")


def test_too_large_site_fails(tmp_path: Path) -> None:
    make_archive(tmp_path, "0.1.0")
    with pytest.raises(ValueError, match="too large"):
        build_site(tmp_path, tmp_path / "site", max_bytes=10)
