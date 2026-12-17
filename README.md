# Clockify Export

Export your Clockify time entries to CSV files, even on the Free plan.

In April/May 2026, Clockify restricted the Free plan: CSV/Excel exports and
reports longer than 31 days now require a paid plan. The API itself, however,
is still available on the Free plan (30 requests/hour/workspace).

This tool uses the **time entries API** (not the reports API), so it is **not**
subject to the 31-day reporting window. It paginates through all your entries
and writes one CSV per calendar month.

## Features

- ✅ **Multi-workspace** — exports all your workspaces (or select with `-w`)
- ✅ **Incremental** — remembers what was exported and only fetches new entries
- ✅ **Monthly CSVs** — one file per calendar month, current month gets re-exported/overwritten
- ✅ **Per-workspace stat** — state is tracked in `~/.config/clockify-export/state.json`
- ✅ **Zero dependencies** — stdlib only (`urllib`, `csv`, `json`), Python ≥ 3.11
- ✅ **Config file** — API key + export path in `~/.config/clockify-export/config.toml`

## Installation

Requires Python 3.11+ and either [mise](https://mise.jdx.dev/) or [uv](https://docs.astral.sh/uv/) for tool installation.

### Install with mise

If you already use `mise`, it supports pipx as backend and can use uv if installed.
The simplest install path is:

```bash
mise use -g uv
mise use -g pipx:clockify-export
```

### Install directly with uv

```bash
uv tool install clockify-export      # from PyPI
# or from a local checkout:
uv tool install .
```

Updates: `uv tool upgrade clockify-export`.

### Development (from a checkout)

```bash
uv sync
```

## Setup

### 1. Create and edit the config file

Generate an API key in Clockify: **Profile → Preferences → API → Manage API Keys → Generate**.
Then create the config file and set your key and any defaults you want to use:

```bash
clockify-export --init-config
# then edit ~/.config/clockify-export/config.toml:
#
#   api_key = "YOUR_KEY"
#   export_dir = "export"
#   refetch = 1
#   workspaces = ["Primary Workspace", "Client Projects"]
```

You can also print the supported keys anytime:

```bash
clockify-export --config-help
```

Alternatively, provide the key via one of the other supported sources (highest priority first):

```bash
# Environment variable
export CLOCKIFY_API_KEY=YOUR_KEY

# .env file in the project directory
echo "CLOCKIFY_API_KEY=YOUR_KEY" > .env

# Command line flag
clockify-export --api-key YOUR_KEY
```

### 2. Export directory

Defaults to `./export`. Override via config file or `-o` flag:

```bash
clockify-export -o /data/clockify
```

### 3. Check the setup and workspace status

Before enabling the daily timer, confirm that the config and workspace discovery look correct:

```bash
clockify-export --status
```

This shows the known workspaces and any saved export state, which helps catch missing or renamed workspaces early.

### 4. Install daily systemd timer

If you installed via PyPI, you can install the user-level systemd service and timer without needing the repo checkout:

```bash
clockify-export --install-systemd
```

This copies the bundled service/timer into `~/.config/systemd/user/` and enables the timer.
The installed service writes the currently resolved `clockify-export` executable path, so installs in a different directory still work correctly.

See below for other options.

## Command-line options

```bash
clockify-export --help
```

The CLI supports the following options:

- `-o, --output-dir` — output directory for CSV files; defaults to `./export` or the config value
- `--api-key` — override the Clockify API key for this run
- `--full` — export everything from the beginning and ignore incremental state
- `--from YYYY-MM[,YYYY-MM-DD]` — export from a specific month/day; always starts at the beginning of the month
- `--last N` — export the last N complete months
- `--refetch N` — re-fetch N months back from the last exported timestamp
- `-w, --workspace NAME` — export only matching workspace names; repeat to select multiple workspaces
- `--status` — show workspace information plus stored export state; includes missing workspaces by ID if the API no longer returns them
- `--config-help` — print supported config keys and example values
- `--init-config` — create a default config file in `~/.config/clockify-export/config.toml`
- `--install-systemd` — install the user-level systemd service and timer for daily exports
- `--no-cache` — skip cached projects/clients/tags and fetch fresh data
- `--version` — print the installed version

## Config file

The config file is read from `~/.config/clockify-export/config.toml`.

Supported keys:

```toml
api_key = "YOUR_KEY"
export_dir = "export"
refetch = 1
workspaces = ["Primary Workspace", "Client Projects"]
```

Priority order is:

1. CLI flags
2. environment variables (`CLOCKIFY_API_KEY`, `CLOCKIFY_EXPORT_DIR`)
3. config file
4. defaults

### Example usage

```bash
# Full export of all workspaces (everything since the beginning)
clockify-export --full

# Incremental export (default — only fetches entries after last run)
clockify-export

# Export only specific workspace(s) by name
clockify-export -w "Primary Workspace"
clockify-export -w "Primary Workspace" -w "Client Projects"

# Or in config.toml:
# workspaces = ["Primary Workspace", "Client Projects"]

# Export since a specific date (ignores incremental state)
clockify-export --from 2026-01-01

# Show workspace status and saved export state
clockify-export --status
```

## Output structure

```
export/
└── <workspace name>/
    └── <year>/
        └── <workspace name>_<year>-<month>.csv
```

Each filename carries the workspace and year, so files stay identifiable even
if you copy or move them out of the directory tree:

```
export/Example Workspace/2026/Example Workspace_2026-09.csv
```

The current, incomplete month uses a dated filename such as
`Example Workspace_2026-09-17.csv`. When the month is complete, the dated
snapshot is removed and replaced by the month filename.

### CSV columns

| Column | Description |
|--------|-------------|
| `Date` | Entry date (YYYY-MM-DD) |
| `Start` | Start time (HH:MM, UTC) |
| `End` | End time (HH:MM, UTC) |
| `Duration (h)` | Duration in decimal hours (e.g. 1.5 = 1h 30m) |
| `Project` | Project name |
| `Customer` | Client/customer name |
| `Task` | Task name |
| `Description` | Entry description |
| `Tags` | Comma-separated tags |
| `Billable` | True/False |
| `Hourly Rate` | Billable rate (e.g. 13.00) |
| `Currency` | Currency code (e.g. EUR) |
| `Type` | Entry type (REGULAR, BREAK, …) |
| `Timezone` | Timezone of the entry (e.g. Europe/Berlin) |

## How incremental export works

The tool stores the last exported date per workspace in
`~/.config/clockify-export/state.json`:

```json
{
  "5e9d613a265d3c117c6f3aeb": {
    "last_exported": "2026-09-30T00:00:00+00:00",
    "updated_at": "2026-09-10T10:20:38.530213+00:00"
  }
}
```

On the next run, entries are fetched starting the day after `last_exported`.
Monthly CSVs are overwritten entirely, so a partially written current month is
always consistent.

## Free plan considerations

- **Rate limit**: 30 API requests/hour/workspace on Free plan. Each page of
  200 entries = 1 request. A full export of thousands of entries can exhaust
  the quota — that's why `--from` and `--full` exist, and why the tool fetches
  tasks only for projects that actually have entries.
- If you hit the rate limit (HTTP 429), wait an hour and run again — the
  incremental state means you won't re-fetch everything.

## Related projects

- [Clockify API docs](https://docs.clockify.me/)
- [damirarh/ClockifyExport](https://github.com/damirarh/ClockifyExport) — C# tool
  using shared reports (paid-only on Free plan now)
- [apet97/clockify-ts-sdk](https://github.com/apet97/clockify-ts-sdk) — community
  TypeScript SDK/CLI

## License

MIT

## Schedule Daily Export via systemd

Use can use systemd timers to call the export regularily.

### Install with mise

[mise](https://mise.jdx.dev) can install the systemd unit automatically:

```bash
mise install-systemd
```

This copies the service/timer files to `~/.config/systemd/user/` and enables the timer.

### Systemd Timer (daily export)

To run the export automatically every day as a systemd user unit:

#### 1. Install the service and timer

```bash
cp systemd/clockify-export.service "$HOME/.config/systemd/user/"
cp systemd/clockify-export.timer "$HOME/.config/systemd/user/"
systemctl --user daemon-reload
systemctl --user enable --now clockify-export.timer
```

#### 2. Set your API key

The unit reads the Clockify API key from the config file.
You can create one via `clockify-export --init-config` and ensure the
`api_key` is set in `~/.config/clockify-export/config.toml`.

#### 3. Manage the timer

The default timer is for daily export. Feel free to adjust `OnUnitActiveSec` if desired.

```bash
# View status
systemctl --user status clockify-export.timer
systemctl --user status clockify-export.service

# Manual run
systemctl --user clockify-export

# Disable
systemctl --user disable --now clockify-export.timer
```

> Note: The service uses `Type=oneshot` so it completes and exits each day.
> Logs can be viewed with `journalctl --user -u clockify-export.service`.

## Thanks

This whole project was generated via opencode and I tried several free models. 🙏
