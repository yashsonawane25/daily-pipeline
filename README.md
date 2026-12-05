# PulseFlow (`daily-pipeline`) — Scheduled Data Ingestion & Report Automation

> **Status:** `Automation Lab (Workflow Path Alignment Pending)` — Python reporting pipeline (`fetch_data.py`) implemented; `daily-pipeline.yml` currently sits at the repository root rather than `.github/workflows/daily-pipeline.yml`, so scheduled GitHub Actions runs are inactive until paths are aligned (inspected commit `3d8e3f64ae`, `2026-04-03`).

PulseFlow (`daily-pipeline`) is a Python + GitHub Actions data aggregation project designed to fetch daily weather, GitHub profile activity, cryptocurrency prices, and Linux host metrics, then generate Markdown and JSON reports (`data/daily-report.md`, `data/latest.json`, `data/history/YYYY-MM-DD.md`) and update the repository automatically.

---

## Problem Statement

Demonstrating scheduled CI/CD automation requires more than static YAML files: it requires repeatable API ingestion, fault-tolerant handling of optional secrets/rate limits, structured artifact output (Markdown + JSON), and idempotent Git commits. This repository implements the Python data pipeline (`fetch_data.py`) and GitHub Actions workflow definition (`daily-pipeline.yml`), though file paths currently need alignment before GitHub Actions can execute it.

---

## Implemented Features vs. Planned / Misaligned

| Feature | Current State in Repository | Status |
| --- | --- | --- |
| **OpenWeatherMap Fetcher (`fetch_weather`)** | Implemented in `fetch_data.py` for `CITY = "Pune"`; skips gracefully if `WEATHER_API_KEY` is unset | Implemented in script |
| **GitHub Profile & Events Fetcher (`fetch_github_stats`)** | Fetches user profile, last 5 public events, and top 5 repos by stars via GitHub REST API | Implemented in script; defaults username to `yashsonawane1` |
| **CoinGecko Crypto Fetcher (`fetch_crypto`)** | Fetches BTC, ETH, and SOL prices in USD and INR plus 24h change (no API key required) | Implemented in script |
| **System / Runner Metrics (`fetch_system_stats`)** | Runs Linux shell commands (`uname`, `uptime`, `nproc`, `free`, `df`, `python3 --version`, `curl -s https://api.ipify.org`) | Implemented in script (Linux-specific) |
| **Report & JSON Generation (`build_report`, `main`)** | Writes `data/daily-report.md`, `data/history/YYYY-MM-DD.md`, `data/latest.json`, and updates `README.md` badge markers | Implemented in script |
| **GitHub Actions Scheduled Workflow (`daily-pipeline.yml`)** | Configured for `cron: '30 18 * * *'` (12:00 AM IST / 18:30 UTC) and `workflow_dispatch` | **Inactive:** stored at repo root instead of `.github/workflows/` and references `scripts/fetch_data.py` |
| **Live Automated Runs & History Archive** | Root `daily-report.md` shows `unavailable` placeholders for external APIs from a local/offline snapshot | **Unverified / Not yet running in CI** |

---

## Architecture

The following diagram compares the **intended** GitHub Actions workflow (`daily-pipeline.yml`) with the actual script behavior (`fetch_data.py`). Note that workflow automation is currently inactive until the file paths are aligned (see [Known Limitations](#known-limitations)).

```mermaid
flowchart LR
  Sched["GitHub Actions Cron / workflow_dispatch (Pending Move to .github/workflows/)"] -.->|"Intended Trigger"| Py["fetch_data.py (Currently at Repo Root)"]
  Py -->|"WEATHER_API_KEY"| OWM["OpenWeatherMap API (Pune)"]
  Py -->|"GITHUB_USERNAME / GITHUB_TOKEN"| GH["GitHub REST API"]
  Py -->|"Public Endpoint"| CG["CoinGecko API (BTC / ETH / SOL)"]
  Py -->|"Linux Shell Commands"| Sys["Runner OS / CPU / Memory / Disk"]
  Py -->|"Writes"| Out1["data/daily-report.md"]
  Py -->|"Archives"| Out2["data/history/YYYY-MM-DD.md"]
  Py -->|"Writes"| Out3["data/latest.json"]
  Py -->|"Updates Markers"| Out4["README.md Badge"]
```

---

## Technology Stack

- **Language:** Python 3.11+ (`os`, `json`, `subprocess`, `datetime`, `requests`)
- **CI/CD:** GitHub Actions (`actions/checkout@v4`, `actions/setup-python@v5`, `cron`, `workflow_dispatch`)
- **APIs:** OpenWeatherMap Current Weather API, GitHub REST API, CoinGecko Simple Price API, `api.ipify.org`
- **Host Utilities (Linux):** `uname`, `uptime`, `nproc`, `free`, `df`, `curl`

---

## Repository Structure

### Actual Structure (Inspected Commit `3d8e3f64ae`)

```text
daily-pipeline/
├── daily-pipeline.yml   # GitHub Actions workflow (currently at root — NOT in .github/workflows/)
├── fetch_data.py        # Main Python pipeline script (currently at root — NOT in scripts/)
├── daily-report.md      # Sample/snapshot report at root (API sections show unavailable)
└── README.md            # Project documentation
```

### Expected Structure (Required by `daily-pipeline.yml`)

```text
daily-pipeline/
├── .github/
│   └── workflows/
│       └── daily-pipeline.yml
├── scripts/
│   └── fetch_data.py
├── data/
│   ├── daily-report.md
│   ├── latest.json
│   └── history/
│       └── YYYY-MM-DD.md
└── README.md
```

---

## Installation & Configuration

### 1. Clone the Repository

```bash
git clone https://github.com/yashsonawane25/daily-pipeline.git
cd daily-pipeline
```

### 2. Align File Locations for GitHub Actions

Before GitHub Actions can discover and execute the pipeline:

```bash
mkdir -p .github/workflows scripts data/history
git mv daily-pipeline.yml .github/workflows/daily-pipeline.yml
git mv fetch_data.py scripts/fetch_data.py
git mv daily-report.md data/daily-report.md
```

Also update the default username in `scripts/fetch_data.py` (line 19) from `yashsonawane1` to `yashsonawane25`, or set the `GH_USERNAME` Actions secret.

### 3. Configure GitHub Repository Secrets & Permissions

Go to **Settings -> Secrets and variables -> Actions -> New repository secret**:

| Secret Name | Value | Required? |
| --- | --- | --- |
| `WEATHER_API_KEY` | Free API key from [openweathermap.org](https://openweathermap.org/api) | Optional (skips weather if unset) |
| `GH_USERNAME` | GitHub username to query (recommended: `yashsonawane25`; script defaults to `yashsonawane1`) | Optional |
| `GH_PAT` | Personal Access Token (`read:user`, `public_repo`) for higher GitHub API rate limits | Optional |

Go to **Settings -> Actions -> General -> Workflow permissions** and enable **Read and write permissions** so the bot can push `data/` and `README.md`.

### 4. Run Locally (Safe Dry Run)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install requests

export GITHUB_USERNAME="yashsonawane25"
# Optional: export WEATHER_API_KEY="your-key"
python3 fetch_data.py
```

> [!NOTE]
> Running `fetch_data.py` locally also updates `README.md` between `<!-- PIPELINE-BADGE-START -->` and `<!-- PIPELINE-BADGE-END -->` if those markers exist.

---

## Testing & Validation

There are currently no automated unit tests or `requirements.txt` in the repository. Validate the script and workflow before enabling scheduled runs:

```bash
# 1. Syntax check
python3 -m py_compile fetch_data.py

# 2. Local execution (creates data/daily-report.md, data/latest.json, data/history/YYYY-MM-DD.md)
GITHUB_USERNAME="yashsonawane25" python3 fetch_data.py

# 3. Verify generated JSON parses cleanly
python3 -m json.tool data/latest.json > /dev/null
```

After relocating `daily-pipeline.yml` to `.github/workflows/daily-pipeline.yml` and `fetch_data.py` to `scripts/fetch_data.py`, trigger **Actions -> Daily Data Pipeline -> Run workflow** (`workflow_dispatch`) and confirm the job succeeds.

---

## Existing Screenshots & Demos

No screenshots are present in the repository. A sample output artifact exists at [`daily-report.md`](daily-report.md) (generated `2026-04-03 03:10 UTC`), showing runner environment stats (`Linux 4.4.0`, `2` CPU cores, `Python 3.12.3`) while Weather, GitHub, and Crypto sections report unavailable due to missing API key / offline environment during that capture.

---

## Security Considerations

1. **Runner Public IP Lookup:** `fetch_system_stats()` executes `curl -s https://api.ipify.org` and writes `runner_ip` into `data/latest.json` (which `daily-pipeline.yml` commits to the public repository). Although GitHub-hosted runner IPs are ephemeral, avoid committing host IP addresses when running on self-hosted or local machines.
2. **Shell Subprocess Execution:** `fetch_system_stats()` uses `subprocess.check_output(cmd, shell=True, text=True)` with hardcoded diagnostic commands. Keep all commands static and never interpolate external/API input into `shell=True`.
3. **Least-Privilege Workflow Token:** `daily-pipeline.yml` requests `permissions: contents: write`, which is appropriate for committing reports; keep `GH_PAT` scoped strictly to read-only public scopes if provided.

---

## Troubleshooting

- **GitHub Actions tab shows 0 workflows:** Move `daily-pipeline.yml` from the repository root into `.github/workflows/daily-pipeline.yml`.
- **`python: can't open file 'scripts/fetch_data.py'`:** Move `fetch_data.py` into `scripts/fetch_data.py` (or update the `run:` step in `daily-pipeline.yml`).
- **`GitHub data unavailable` or wrong profile shown:** Check `GH_USERNAME` secret or fix the fallback `yashsonawane1` in `fetch_data.py`; if rate-limited (HTTP 403), configure `GH_PAT`.
- **`System` metrics show `N/A` on Windows/macOS:** Commands like `nproc`, `free -h`, and `uptime -p` target Ubuntu/Linux runners (`ubuntu-latest`).

---

## Known Limitations

- **Misaligned File Layout:** `daily-pipeline.yml` expects `.github/workflows/daily-pipeline.yml`, `scripts/fetch_data.py`, and `data/`, whereas the inspected commit (`3d8e3f64ae`) places `daily-pipeline.yml`, `fetch_data.py`, and `daily-report.md` at the repository root.
- **Wrong Default GitHub Username:** `fetch_data.py` defaults `GITHUB_USERNAME` to `"yashsonawane1"` instead of `"yashsonawane25"`.
- **No `requirements.txt`:** `daily-pipeline.yml` runs `pip install requests` directly without pinned dependency versions.
- **Linux-Only System Stats:** `fetch_system_stats()` assumes Linux coreutils (`free`, `nproc`, `uptime -p`).

---

## Future Improvements

- Relocate `daily-pipeline.yml` to `.github/workflows/daily-pipeline.yml` and `fetch_data.py` to `scripts/fetch_data.py`, then verify a real `workflow_dispatch` execution before re-enabling a dynamic status badge.
- Update default `GITHUB_USERNAME` to `yashsonawane25` and remove `runner_ip` collection from `data/latest.json`.
- Add `requirements.txt` with pinned versions and `pytest` unit tests mocking `requests.get`.
- Add `platform` / `psutil` fallbacks so local runs on Windows/macOS produce clean system metrics.

---

## Original Contributions & Upstream Attribution / License

- **Author:** Yash Sonawane (`yashsonawane25`).
- **License:** No `LICENSE` file is currently present in the repository. Add a `LICENSE` file (e.g., MIT) if intended for public reuse or forks.