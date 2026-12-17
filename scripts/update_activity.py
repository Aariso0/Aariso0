#!/usr/bin/env python3

from __future__ import annotations

import html
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

USERNAME = os.environ.get("GITHUB_USERNAME", "Aariso0")
ROOT = Path(__file__).resolve().parents[1]
README_PATH = ROOT / "README.md"
INDEX_PATH = ROOT / "websites" / "index.html"
SNAPSHOT_PATH = ROOT / "profile" / "activity-snapshot.json"

README_START = "<!-- ACTIVITY_START -->"
README_END = "<!-- ACTIVITY_END -->"
SITE_START = "<!-- WEEKLY_PROJECTS_START -->"
SITE_END = "<!-- WEEKLY_PROJECTS_END -->"

TZ = ZoneInfo("Asia/Kolkata")
WINDOW_DAYS = 7
MAX_ITEMS = 3
MIN_TOTAL_COMMITS = 3
MAX_REPOS = 60

DENY = {
    USERNAME.casefold(),
    f"{USERNAME}.github.io".casefold(),
}


def gh_get(url: str):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "aariso0-activity-updater",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = Request(url, headers=headers)
    with urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def short(text: str, limit: int = 140) -> str:
    text = " ".join((text or "").replace("\r", " ").replace("\n", " ").split()).strip()
    if len(text) <= limit:
        return text
    return text[: limit - 3].rstrip() + "..."


def replace_block(content: str, start: str, end: str, block: str) -> str:
    s = content.find(start)
    e = content.find(end)
    if s == -1 or e == -1 or e < s:
        raise RuntimeError(f"Markers not found: {start}")
    return content[:s] + f"{start}\n{block}\n{end}" + content[e + len(end):]


def iso_z(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def fmt_ist(dt: datetime) -> str:
    return dt.astimezone(TZ).strftime("%d %b %Y, %I:%M %p IST")


def repo_commit_count(repo_name: str, since: str, until: str) -> int:
    owner = quote(USERNAME, safe="")
    name = quote(repo_name, safe="")
    total = 0
    page = 1
    while True:
        url = (
            f"https://api.github.com/repos/{owner}/{name}/commits"
            f"?author={owner}&since={quote(since, safe='')}&until={quote(until, safe='')}&per_page=100&page={page}"
        )
        try:
            commits = gh_get(url)
        except Exception:
            return total
        if not isinstance(commits, list) or not commits:
            return total
        for commit in commits:
            author = (commit.get("author") or {}).get("login") or ""
            if author and author.casefold() != USERNAME.casefold():
                continue
            commit_author = ((commit.get("commit") or {}).get("author") or {}).get("name") or ""
            if commit_author.endswith("[bot]"):
                continue
            parents = commit.get("parents") or []
            if isinstance(parents, list) and len(parents) > 1:
                continue
            total += 1
        if len(commits) < 100:
            return total
        page += 1
        if page > 10:
            return total


def normalize_repo(repo: dict, commits: int) -> dict:
    name = repo.get("name") or ""
    full_name = repo.get("full_name") or f"{USERNAME}/{name}"
    return {
        "repository_id": repo.get("node_id") or str(repo.get("id") or full_name),
        "full_name": full_name,
        "name": name,
        "url": repo.get("html_url") or f"https://github.com/{full_name}",
        "description": short(repo.get("description") or "No description provided."),
        "language": repo.get("language") or "Code",
        "commits": commits,
    }


def rank_repositories(candidates: list[dict]) -> list[dict]:
    unique: dict[str, dict] = {}
    for item in candidates:
        commits = int(item.get("commits") or 0)
        if commits <= 0:
            continue
        key = str(item.get("repository_id") or item.get("full_name") or item.get("name") or "").casefold()
        if not key:
            continue
        existing = unique.get(key)
        if existing is None or commits > int(existing.get("commits") or 0):
            unique[key] = {**item, "commits": commits}
    ranked = list(unique.values())
    ranked.sort(key=lambda r: (-int(r.get("commits") or 0), str(r.get("full_name") or r.get("name") or "").casefold()))
    return ranked


def select_repositories(candidates: list[dict], max_items: int = MAX_ITEMS) -> list[dict]:
    return rank_repositories(candidates)[:max_items]


def fetch_candidates(window_end: datetime, window_start: datetime) -> list[dict]:
    since = iso_z(window_start)
    until = iso_z(window_end)
    repos_url = (
        f"https://api.github.com/users/{quote(USERNAME, safe='')}/repos"
        f"?type=owner&sort=pushed&direction=desc&per_page={MAX_REPOS}"
    )
    repos = gh_get(repos_url)
    candidates = []
    for repo in repos:
        name = repo.get("name") or ""
        if not name:
            continue
        fold = name.casefold()
        if fold in DENY or repo.get("fork") or repo.get("archived") or repo.get("private"):
            continue
        pushed_at = repo.get("pushed_at")
        if pushed_at:
            try:
                pushed_dt = datetime.fromisoformat(pushed_at.replace("Z", "+00:00"))
                if pushed_dt < window_start:
                    continue
            except ValueError:
                pass
        count = repo_commit_count(name, since, until)
        if count <= 0:
            continue
        candidates.append(normalize_repo(repo, count))
    return candidates


def load_snapshot() -> dict | None:
    if not SNAPSHOT_PATH.exists():
        return None
    try:
        return json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
    except Exception:
        return None


def save_snapshot(snapshot: dict) -> None:
    SNAPSHOT_PATH.parent.mkdir(parents=True, exist_ok=True)
    SNAPSHOT_PATH.write_text(json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def select_snapshot() -> dict:
    now = datetime.now(timezone.utc).replace(microsecond=0)
    window_end = now.replace(hour=0, minute=0, second=0)
    window_start = window_end - timedelta(days=WINDOW_DAYS)
    meta = {
        "period_start_utc": iso_z(window_start),
        "period_end_utc": iso_z(window_end),
        "period_start_ist": fmt_ist(window_start),
        "period_end_ist": fmt_ist(window_end),
        "generated_at_utc": iso_z(now),
        "window_days": WINDOW_DAYS,
        "minimum_total_commits": MIN_TOTAL_COMMITS,
        "max_repositories": MAX_ITEMS,
    }
    try:
        candidates = fetch_candidates(window_end, window_start)
    except Exception as exc:
        print(f"Activity fetch failed: {exc}")
        existing = load_snapshot()
        if existing:
            print("Keeping previous qualifying activity snapshot.")
            return existing
        return {
            "status": "no-data",
            **meta,
            "total_qualifying_commits": 0,
            "repositories": [],
            "note": "Not enough recent qualifying activity yet.",
        }

    ranked = rank_repositories(candidates)
    total = sum(int(item.get("commits") or 0) for item in ranked)
    selected = ranked[:MAX_ITEMS]
    meta["total_qualifying_commits"] = total

    if total >= MIN_TOTAL_COMMITS and selected:
        snapshot = {
            "status": "ok",
            **meta,
            "selection_policy": "Repositories with >=1 qualifying commit in the reporting window, ranked by commit count desc then full_name asc; max 3 distinct repositories.",
            "repositories": selected,
        }
        save_snapshot(snapshot)
        print(f"New qualifying snapshot saved ({total} commits across selected repositories).")
        return snapshot

    existing = load_snapshot()
    if existing and existing.get("repositories"):
        print(f"Current window has {total} qualifying commits (< {MIN_TOTAL_COMMITS}); keeping previous snapshot.")
        return existing

    return {
        "status": "insufficient",
        **meta,
        "repositories": [],
        "note": "Not enough recent qualifying activity yet.",
    }


def render_readme(snapshot: dict) -> str:
    repos = select_repositories(snapshot.get("repositories") or [], MAX_ITEMS)
    if not repos:
        note = snapshot.get("note") or "Not enough recent qualifying activity yet."
        return f"_{html.escape(note)}_"
    start = snapshot.get("period_start_ist") or "N/A"
    end = snapshot.get("period_end_ist") or "N/A"
    total = snapshot.get("total_qualifying_commits", 0)
    lines = [
        f"<sub>Reporting window: {html.escape(start)} to {html.escape(end)} · {total} qualifying commits across selected repositories</sub>",
        "",
        "| Repository | Commits | Primary language | Focus |",
        "|---|---:|---|---|",
    ]
    for item in repos:
        name = html.escape(item.get("name") or item.get("full_name") or "Repository")
        url = html.escape(item.get("url") or "#", quote=True)
        commits = int(item.get("commits") or 0)
        lang = html.escape(item.get("language") or "Code")
        desc = html.escape(short(item.get("description") or "No description provided.", 100))
        lines.append(f"| [{name}]({url}) | {commits} | {lang} | {desc} |")
    return "\n".join(lines)


def render_site(snapshot: dict) -> str:
    repos = select_repositories(snapshot.get("repositories") or [], MAX_ITEMS)
    if not repos:
        note = snapshot.get("note") or "No public commit activity in the last 7 days. This section updates automatically when new activity appears."
        return f"""      <div class="weekly-card weekly-card-empty">
        <div class="weekly-top">
          <p class="project-type">This week</p>
          <p class="weekly-metric">0 commits</p>
        </div>
        <h3 class="weekly-name">Building quietly</h3>
        <p class="weekly-desc">{html.escape(note)}</p>
        <div class="weekly-foot">
          <span class="project-meta">GitHub</span>
          <span class="project-link">Check back soon</span>
        </div>
      </div>"""
    cards = []
    for item in repos:
        name = html.escape(item.get("name") or item.get("full_name") or "Repository")
        url = html.escape(item.get("url") or "#", quote=True)
        desc = html.escape(short(item.get("description") or "No description provided."))
        lang = html.escape(item.get("language") or "Code")
        commits = int(item.get("commits") or 0)
        label = f"{commits} commit" if commits == 1 else f"{commits} commits"
        cards.append(f"""      <a class="weekly-card" href="{url}" target="_blank" rel="noopener noreferrer">
        <div class="weekly-top">
          <p class="project-type">Active this week</p>
          <p class="weekly-metric">{label}</p>
        </div>
        <h3 class="weekly-name">{name}</h3>
        <p class="weekly-desc">{desc}</p>
        <div class="weekly-foot">
          <span class="project-meta">{lang}</span>
          <span class="project-link">View on GitHub</span>
        </div>
      </a>""")
    return "\n".join(cards)


def update_file(path: Path, start: str, end: str, block: str) -> bool:
    content = path.read_text(encoding="utf-8")
    updated = replace_block(content, start, end, block)
    if updated == content:
        return False
    path.write_text(updated, encoding="utf-8")
    return True


def main() -> int:
    snapshot = select_snapshot()
    readme_changed = update_file(README_PATH, README_START, README_END, render_readme(snapshot))
    site_changed = update_file(INDEX_PATH, SITE_START, SITE_END, render_site(snapshot))
    print("README updated." if readme_changed else "README already up to date.")
    print("index.html updated." if site_changed else "index.html already up to date.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
