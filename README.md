# 📊 Daily Data Pipeline

A real-world GitHub Actions pipeline that automatically fetches live data every day,
processes it, and commits a structured report back to this repo.

<!-- PIPELINE-BADGE-START -->
![Last Pipeline Run](https://img.shields.io/badge/Last%20Pipeline%20Run-2026--04--03-brightgreen?style=flat-square&logo=githubactions)
<!-- PIPELINE-BADGE-END -->

---

## What it does

Every day at 12:00 AM IST, GitHub Actions:

1. **Fetches** live data from 3 sources:
   - 🌤️ Weather in Pune (OpenWeatherMap API)
   - 🐙 Your GitHub profile stats & recent activity (GitHub API)
   - 💰 Crypto prices — BTC, ETH, SOL (CoinGecko API)

2. **Collects** runner environment stats (CPU, memory, disk, OS)

3. **Processes** everything into a clean markdown report

4. **Commits & pushes** the update with a timestamped message

5. **Archives** a daily snapshot under `data/history/`

---

## Project Structure

```
.
├── .github/
│   └── workflows/
│       └── daily-pipeline.yml   # Scheduled workflow
├── scripts/
│   └── fetch_data.py            # Main pipeline script
├── data/
│   ├── daily-report.md          # Latest report (auto-updated)
│   ├── latest.json              # Raw JSON data
│   └── history/                 # Daily snapshots (YYYY-MM-DD.md)
└── README.md
```

---

## Setup Instructions

### 1. Fork / clone this repo

```bash
git clone https://github.com/YOUR_USERNAME/daily-pipeline.git
cd daily-pipeline
```

### 2. Add GitHub Secrets

Go to **Settings → Secrets and variables → Actions → New repository secret**

| Secret Name | Value | Required? |
|-------------|-------|-----------|
| `WEATHER_API_KEY` | Get free key from [openweathermap.org](https://openweathermap.org/api) | Optional |
| `GH_USERNAME` | Your GitHub username (e.g. `yashsonawane1`) | Optional |
| `GH_PAT` | Personal Access Token (for higher rate limits) | Optional |

> **Note:** The pipeline works without secrets — crypto and GitHub public data need no auth. Weather requires a free API key.

### 3. Enable workflow permissions

Go to **Settings → Actions → General → Workflow permissions**
→ Select **"Read and write permissions"** → Save

### 4. Trigger manually to test

Go to **Actions → Daily Data Pipeline → Run workflow**

---

## Secrets Setup Guide

### OpenWeatherMap (Free)
1. Sign up at [openweathermap.org](https://openweathermap.org/)
2. Go to API Keys → copy your key
3. Add as `WEATHER_API_KEY` secret

### GitHub PAT (Optional — removes rate limit)
1. Go to GitHub → Settings → Developer settings → Personal access tokens
2. Generate token with `read:user` and `public_repo` scopes
3. Add as `GH_PAT` secret

---

## Output

The pipeline writes three files on every run:

- **`data/daily-report.md`** — human-readable markdown report
- **`data/latest.json`** — structured JSON for any further processing
- **`data/history/YYYY-MM-DD.md`** — archived daily snapshot

---

## Skills demonstrated

- GitHub Actions (scheduled workflows, `workflow_dispatch`, secrets)
- Python scripting (HTTP requests, JSON processing, file I/O)
- Git automation inside CI (config, add, commit, push)
- REST API integration (OpenWeatherMap, GitHub API, CoinGecko)
- System-level data collection via Bash subprocess calls
- Real commit history with meaningful automated messages

---

*Built as a DevOps portfolio project. All data is fetched from public/free APIs.*
