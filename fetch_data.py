#!/usr/bin/env python3
"""
Daily Data Pipeline
Fetches real-world data from multiple sources, processes it,
and writes a structured markdown report + JSON data files.
"""

import os
import json
import subprocess
import requests
from datetime import datetime, timezone

# ──────────────────────────────────────────────
# Config
# ──────────────────────────────────────────────
WEATHER_API_KEY  = os.environ.get("WEATHER_API_KEY", "")
GITHUB_USERNAME  = os.environ.get("GITHUB_USERNAME", "yashsonawane1")
GITHUB_TOKEN     = os.environ.get("GITHUB_TOKEN", "")
CITY             = "Pune"
NOW              = datetime.now(timezone.utc)
DATE_STR         = NOW.strftime("%Y-%m-%d")
DATETIME_STR     = NOW.strftime("%Y-%m-%d %H:%M UTC")

os.makedirs("data", exist_ok=True)
os.makedirs("data/history", exist_ok=True)


# ──────────────────────────────────────────────
# 1. Weather — OpenWeatherMap free tier
# ──────────────────────────────────────────────
def fetch_weather():
    if not WEATHER_API_KEY:
        print("⚠️  WEATHER_API_KEY not set — skipping weather fetch")
        return None
    try:
        url = (
            f"https://api.openweathermap.org/data/2.5/weather"
            f"?q={CITY}&appid={WEATHER_API_KEY}&units=metric"
        )
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        d = r.json()
        return {
            "city":        d["name"],
            "temp_c":      round(d["main"]["temp"], 1),
            "feels_like":  round(d["main"]["feels_like"], 1),
            "humidity":    d["main"]["humidity"],
            "condition":   d["weather"][0]["description"].capitalize(),
            "wind_kmh":    round(d["wind"]["speed"] * 3.6, 1),
            "visibility_km": round(d.get("visibility", 0) / 1000, 1),
        }
    except Exception as e:
        print(f"⚠️  Weather fetch failed: {e}")
        return None


# ──────────────────────────────────────────────
# 2. GitHub Profile Stats — public API (no auth needed for basic info)
# ──────────────────────────────────────────────
def fetch_github_stats():
    try:
        headers = {"Accept": "application/vnd.github+json"}
        if GITHUB_TOKEN:
            headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"

        # Profile
        r = requests.get(
            f"https://api.github.com/users/{GITHUB_USERNAME}",
            headers=headers, timeout=10
        )
        r.raise_for_status()
        u = r.json()

        # Recent events (last 5 public actions)
        ev = requests.get(
            f"https://api.github.com/users/{GITHUB_USERNAME}/events/public?per_page=5",
            headers=headers, timeout=10
        )
        events = []
        if ev.ok:
            for e in ev.json()[:5]:
                events.append({
                    "type": e.get("type", ""),
                    "repo": e.get("repo", {}).get("name", ""),
                    "date": e.get("created_at", "")[:10],
                })

        # Top repos by stars
        repos_r = requests.get(
            f"https://api.github.com/users/{GITHUB_USERNAME}/repos?sort=stars&per_page=5",
            headers=headers, timeout=10
        )
        top_repos = []
        if repos_r.ok:
            for repo in repos_r.json():
                top_repos.append({
                    "name":        repo["name"],
                    "stars":       repo["stargazers_count"],
                    "forks":       repo["forks_count"],
                    "language":    repo.get("language", "N/A"),
                    "description": (repo.get("description") or "")[:60],
                })

        return {
            "username":      u["login"],
            "name":          u.get("name", ""),
            "public_repos":  u["public_repos"],
            "followers":     u["followers"],
            "following":     u["following"],
            "recent_events": events,
            "top_repos":     top_repos,
        }
    except Exception as e:
        print(f"⚠️  GitHub fetch failed: {e}")
        return None


# ──────────────────────────────────────────────
# 3. Crypto Prices — CoinGecko (no auth needed)
# ──────────────────────────────────────────────
def fetch_crypto():
    try:
        url = (
            "https://api.coingecko.com/api/v3/simple/price"
            "?ids=bitcoin,ethereum,solana&vs_currencies=usd,inr"
            "&include_24hr_change=true"
        )
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        d = r.json()
        result = {}
        for coin in ["bitcoin", "ethereum", "solana"]:
            if coin in d:
                result[coin] = {
                    "usd":        d[coin].get("usd"),
                    "inr":        d[coin].get("inr"),
                    "change_24h": round(d[coin].get("usd_24h_change", 0), 2),
                }
        return result
    except Exception as e:
        print(f"⚠️  Crypto fetch failed: {e}")
        return None


# ──────────────────────────────────────────────
# 4. System / Runner Stats
# ──────────────────────────────────────────────
def fetch_system_stats():
    def run(cmd):
        try:
            return subprocess.check_output(cmd, shell=True, text=True).strip()
        except Exception:
            return "N/A"

    return {
        "os":        run("uname -sr"),
        "uptime":    run("uptime -p"),
        "cpu_cores": run("nproc"),
        "memory":    run("free -h | awk '/^Mem:/ {print $2\" total, \"$3\" used, \"$4\" free\"}'"),
        "disk":      run('df -h / | awk \'NR==2 {print $2" total, "$3" used, "$5" used%"}\''),
        "python":    run("python3 --version"),
        "runner_ip": run("curl -s https://api.ipify.org || echo 'N/A'"),
    }


# ──────────────────────────────────────────────
# 5. Build Markdown Report
# ──────────────────────────────────────────────
def build_report(weather, github, crypto, system):
    lines = [
        f"# 📊 Daily Pipeline Report — {DATE_STR}",
        f"\n> Auto-generated on {DATETIME_STR} by GitHub Actions\n",
        "---\n",
    ]

    # Weather
    lines.append("## 🌤️ Weather — Pune, India\n")
    if weather:
        lines += [
            f"| Metric | Value |",
            f"|--------|-------|",
            f"| 🌡️ Temperature | {weather['temp_c']}°C (feels like {weather['feels_like']}°C) |",
            f"| 💧 Humidity | {weather['humidity']}% |",
            f"| 🌬️ Wind Speed | {weather['wind_kmh']} km/h |",
            f"| 👁️ Visibility | {weather['visibility_km']} km |",
            f"| ☁️ Condition | {weather['condition']} |",
            "",
        ]
    else:
        lines.append("_Weather data unavailable (API key not configured)_\n")

    # GitHub
    lines.append("## 🐙 GitHub Activity\n")
    if github:
        lines += [
            f"**Profile:** [{github['username']}](https://github.com/{github['username']})"
            + (f" — {github['name']}" if github.get("name") else ""),
            "",
            f"| Stat | Count |",
            f"|------|-------|",
            f"| 📦 Public Repos | {github['public_repos']} |",
            f"| 👥 Followers | {github['followers']} |",
            f"| 👣 Following | {github['following']} |",
            "",
        ]
        if github.get("top_repos"):
            lines.append("**Top Repos by Stars:**\n")
            lines.append("| Repo | ⭐ Stars | 🍴 Forks | Language |")
            lines.append("|------|---------|---------|----------|")
            for r in github["top_repos"]:
                lines.append(f"| {r['name']} | {r['stars']} | {r['forks']} | {r['language']} |")
            lines.append("")

        if github.get("recent_events"):
            lines.append("**Recent Activity:**\n")
            for ev in github["recent_events"]:
                action = ev["type"].replace("Event", "")
                lines.append(f"- `{ev['date']}` **{action}** on `{ev['repo']}`")
            lines.append("")
    else:
        lines.append("_GitHub data unavailable_\n")

    # Crypto
    lines.append("## 💰 Crypto Prices (USD / INR)\n")
    if crypto:
        lines += [
            "| Coin | USD | INR | 24h Change |",
            "|------|-----|-----|------------|",
        ]
        icons = {"bitcoin": "₿ Bitcoin", "ethereum": "Ξ Ethereum", "solana": "◎ Solana"}
        for coin, icon in icons.items():
            if coin in crypto:
                c = crypto[coin]
                change = c["change_24h"]
                arrow = "🟢 +" if change >= 0 else "🔴 "
                lines.append(
                    f"| {icon} | ${c['usd']:,} | ₹{c['inr']:,} | {arrow}{change}% |"
                )
        lines.append("")
    else:
        lines.append("_Crypto data unavailable_\n")

    # System
    lines.append("## 🖥️ Runner Environment\n")
    if system:
        lines += [
            f"| Property | Value |",
            f"|----------|-------|",
            f"| OS | {system['os']} |",
            f"| Uptime | {system['uptime']} |",
            f"| CPU Cores | {system['cpu_cores']} |",
            f"| Memory | {system['memory']} |",
            f"| Disk | {system['disk']} |",
            f"| Python | {system['python']} |",
            "",
        ]

    lines += [
        "---",
        "",
        f"_Pipeline run completed at {DATETIME_STR}_  ",
        "_Powered by GitHub Actions · OpenWeatherMap · GitHub API · CoinGecko_",
    ]

    return "\n".join(lines)


# ──────────────────────────────────────────────
# 6. Update README streak badge
# ──────────────────────────────────────────────
def update_readme(report_date):
    readme_path = "README.md"
    badge_line = (
        f"![Last Pipeline Run](https://img.shields.io/badge/Last%20Pipeline%20Run-"
        f"{report_date.replace('-', '--')}-brightgreen?style=flat-square&logo=githubactions)"
    )
    marker_start = "<!-- PIPELINE-BADGE-START -->"
    marker_end   = "<!-- PIPELINE-BADGE-END -->"

    if not os.path.exists(readme_path):
        content = f"# Daily Data Pipeline\n\n{marker_start}\n{badge_line}\n{marker_end}\n\n"
        content += "See [`data/daily-report.md`](data/daily-report.md) for the latest report.\n"
    else:
        with open(readme_path) as f:
            content = f.read()

        if marker_start in content:
            before = content.split(marker_start)[0]
            after  = content.split(marker_end)[1]
            content = f"{before}{marker_start}\n{badge_line}\n{marker_end}{after}"
        else:
            content += f"\n\n{marker_start}\n{badge_line}\n{marker_end}\n"

    with open(readme_path, "w") as f:
        f.write(content)
    print("✅ README badge updated")


# ──────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────
def main():
    print(f"🚀 Pipeline started — {DATETIME_STR}")

    print("🌤️  Fetching weather...")
    weather = fetch_weather()

    print("🐙 Fetching GitHub stats...")
    github = fetch_github_stats()

    print("💰 Fetching crypto prices...")
    crypto = fetch_crypto()

    print("🖥️  Collecting system stats...")
    system = fetch_system_stats()

    # Build report
    report = build_report(weather, github, crypto, system)

    # Write current report
    report_path = "data/daily-report.md"
    with open(report_path, "w") as f:
        f.write(report)
    print(f"✅ Report written → {report_path}")

    # Archive snapshot by date
    archive_path = f"data/history/{DATE_STR}.md"
    with open(archive_path, "w") as f:
        f.write(report)
    print(f"✅ Archived → {archive_path}")

    # Write raw JSON for further processing
    raw = {
        "date":    DATE_STR,
        "weather": weather,
        "github":  github,
        "crypto":  crypto,
        "system":  system,
    }
    with open("data/latest.json", "w") as f:
        json.dump(raw, f, indent=2)
    print("✅ Raw data → data/latest.json")

    # Update README badge
    update_readme(DATE_STR)

    print("🎉 Pipeline complete!")


if __name__ == "__main__":
    main()
