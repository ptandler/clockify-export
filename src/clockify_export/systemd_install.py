"""Helpers for installing the daily systemd timer for clockify-export."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path


def _resolve_clockify_export_binary() -> str:
    """Return the executable path for the installed clockify-export command."""
    executable = shutil.which("clockify-export")
    if executable:
        return executable

    # If the tool was installed in a managed environment without a PATH entry
    # available to systemd, try common pipx locations as a fallback.
    for candidate in (
        Path.home() / ".local" / "bin" / "clockify-export",
        Path.home() / ".local" / "share" / "mise" / "installs" / "pipx-clockify-export" / "latest" / "bin" / "clockify-export",
        Path.home() / ".local" / "share" / "pipx" / "venvs" / "clockify-export" / "bin" / "clockify-export",
        Path.home() / ".local" / "share" / "uv" / "tools" / "clockify-export" / "bin" / "clockify-export",
    ):
        if candidate.exists():
            return str(candidate)

    return "clockify-export"


def install_systemd_user_units() -> None:
    """Install the user systemd timer and service for daily exports."""
    target_dir = Path.home() / ".config" / "systemd" / "user"
    target_dir.mkdir(parents=True, exist_ok=True)

    bundled_dir = Path(__file__).resolve().parent / "systemd"
    service_source = (bundled_dir / "clockify-export.service").read_text(encoding="utf-8")
    service_source = service_source.replace("ExecStart=%h/.local/bin/clockify-export", f"ExecStart={_resolve_clockify_export_binary()}")
    (target_dir / "clockify-export.service").write_text(service_source, encoding="utf-8")
    (target_dir / "clockify-export.timer").write_text(
        (bundled_dir / "clockify-export.timer").read_text(encoding="utf-8"),
        encoding="utf-8",
    )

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
