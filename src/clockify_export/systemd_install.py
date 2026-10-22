"""Helpers for installing the daily systemd timer for clockify-export."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def install_systemd_user_units() -> None:
    """Install the user systemd timer and service for daily exports."""
    target_dir = Path.home() / ".config" / "systemd" / "user"
    target_dir.mkdir(parents=True, exist_ok=True)

    bundled_dir = Path(__file__).resolve().parent / "systemd"
    for target_name in ("clockify-export.service", "clockify-export.timer"):
        source = bundled_dir / target_name
        (target_dir / target_name).write_text(source.read_text(encoding="utf-8"), encoding="utf-8")

    for command in (
        ["systemctl", "--user", "daemon-reload"],
        ["systemctl", "--user", "enable", "--now", "clockify-export.timer"],
    ):
        try:
            subprocess.run(command, check=True, capture_output=True, text=True)
        except (FileNotFoundError, subprocess.CalledProcessError) as exc:
            print(f"Warning: unable to run {' '.join(command)}: {exc}", file=sys.stderr)

    print(f"Installed systemd user units in {target_dir}")
    print("Use: systemctl --user status clockify-export.timer")
