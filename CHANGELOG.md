# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.3.2] - 2026-12-17

### Added
- `mise run bump-version <patch|minor|major>` moves unreleased notes under the new version and adds the release date.

### Fixed
- Remove dated snapshots after writing a completed month, and use `<workspace>_yyyy-mm-dd.csv` for the current-month snapshot.

## [0.3.1] - 2026-10-31

### Fixed
- `--install-systemd` now uses the path of the running executable when writing the systemd service.

## [0.3.0] - 2026-10-22

### Added
- CLI config help now documents supported config entries and example values (`--config-help`).
- Workspace subset exports can be configured via `workspaces = [...]` in config or repeated `-w/--workspace` flags.
- `clockify-export --install-systemd` and `mise install-systemd` installs the user-level systemd service and timer for daily exports.
- `--status` now shows workspace names with IDs and marks stale state entries that are missing from the API.

### Changed
- Export state now stores each workspace name alongside the last exported timestamp so deleted or renamed workspaces remain identifiable.
- Updated project plan status: workspace subset workflow, config help, and user systemd installation are complete and documented.

## [0.2.0] - 2026-09-18

### Added
- Auto-refresh cache when unknown project/client/tag ID encountered during entry processing
- Cache for workspaces, projects, clients, tags with 1-week expiry
- `--no-cache` flag to bypass cache and force fresh API fetch
- Current month CSV includes date in filename (e.g., `...-2026-09-17.csv`)
- Auto-cleanup of old current-month files with different dates
- Mutually exclusive date range options: `--from`, `--last`, `--refetch`

### Changed
- Removed `last` option from config file (prevents inconsistent behavior)
- `last` is now CLI-only flag
- Cache now stores timestamp and expires after 1 week

### Fixed
- Cache validation: expired cache entries are ignored

---

## [0.1.0] - 2026-09-10

### Added
- Initial release
- Multi-workspace export
- Incremental export with state tracking
- Monthly CSV output per workspace/year
- Config file support (`~/.config/clockify-export/config.toml`)
- `--full`, `--from`, `--last`, `--refetch`, `--workspace`, `--status` flags
- Zero dependencies (stdlib only)
- systemd timer support for scheduled exports
