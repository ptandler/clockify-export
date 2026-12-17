#!/usr/bin/env python3
import re
import sys
from datetime import date
from pathlib import Path


def release_changelog(path: Path, version: str) -> None:
    content = path.read_text()
    heading = "## [Unreleased]"
    if content.count(heading) != 1:
        raise ValueError(f"Expected exactly one {heading} heading in {path}")

    release_heading = f"## [{version}] - {date.today().isoformat()}"
    if re.search(rf"^## \[{re.escape(version)}\](?:\s|$)", content, re.MULTILINE):
        raise ValueError(f"Release {version} already exists in {path}")

    content = content.replace(
        heading,
        f"{heading}\n\n{release_heading}",
        1,
    )
    path.write_text(content)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: release_changelog.py VERSION")
    try:
        release_changelog(Path("CHANGELOG.md"), sys.argv[1])
    except ValueError as error:
        raise SystemExit(str(error)) from error
