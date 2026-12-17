import re
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest


SCRIPT = Path(__file__).parents[1] / "mise-tasks" / "release_changelog.py"


def test_release_changelog_moves_unreleased_notes_to_dated_version(tmp_path):
    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text(
        "# Changelog\n\n"
        "## [Unreleased]\n\n"
        "### Fixed\n- Fix a bug\n\n"
        "## [0.3.1]\n\n"
        "### Added\n- Old feature\n"
    )

    subprocess.run([sys.executable, str(SCRIPT), "0.3.2"], cwd=tmp_path, check=True)

    content = changelog.read_text()
    assert re.search(r"## \[Unreleased\]\n\n## \[0\.3\.2\] - \d{4}-\d{2}-\d{2}", content)
    assert f"## [0.3.2] - {date.today().isoformat()}" in content
    assert content.index("- Fix a bug") < content.index("## [0.3.1]")
    assert "## [Unreleased]\n\n## [0.3.2]" in content


@pytest.mark.parametrize(
    ("content", "version", "message"),
    [
        ("# Changelog\n", "0.3.2", "Expected exactly one"),
        ("## [Unreleased]\n\n## [0.3.2]\n", "0.3.2", "already exists"),
    ],
)
def test_release_changelog_rejects_invalid_structure(tmp_path, content, version, message):
    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text(content)

    result = subprocess.run(
        [sys.executable, str(SCRIPT), version],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )

    assert result.returncode != 0
    assert message in result.stderr
    assert changelog.read_text() == content
