#!/usr/bin/env python3

from __future__ import annotations

import html
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

USERNAME = os.environ.get("GITHUB_USERNAME", "Aariso0")
ROOT = Path(__file__).resolve().parents[1]
README_PATH = ROOT / "README.md"
INDEX_PATH = ROOT / "websites" / "index.html"

README_START = "<!-- PINNED_PROJECTS_START -->"
README_END = "<!-- PINNED_PROJECTS_END -->"
SITE_START = "<!-- PINNED_PROJECTS_START -->"
SITE_END = "<!-- PINNED_PROJECTS_END -->"

MAX_PINNED_FETCH = 6

FALLBACK = [
    {
        "name": "Project-Artinarey",
        "url": "https://github.com/Aariso0/Project-Artinarey",
        "description": "A local desktop application for running multiple AI coding agents in parallel on one Git project, with isolated worktrees and controlled merges.",
        "language": "TypeScript",
    },
    {
        "name": "Buddy",
        "url": "https://github.com/Aariso0/Buddy",
        "description": "A local-first meeting and lecture recorder that captures system audio, microphone input, and slide content on the user's machine.",
        "language": "Rust",
    },
    {
        "name": "helper",
        "url": "https://github.com/Aariso0/helper",
        "description": "An offline Android application for teachers with attendance tracking, feedback, homework sharing, and exam result workflows.",
        "language": "Kotlin",
    },
]


def gh_graphql(query: str, variables: dict) -> dict:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        raise RuntimeError("No GitHub token available for GraphQL request")
    req = Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/vnd.github+json",
            "User-Agent": "aariso0-pinned-updater",
        },
    )
    with urlopen(req, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if payload.get("errors"):
        raise RuntimeError(str(payload["errors"][:1]))
    return payload.get("data") or {}


def fetch_pinned() -> list[dict]:
    query = """
    query($login: String!, $first: Int!) {
      user(login: $login) {
        pinnedItems(first: $first, types: REPOSITORY) {
          nodes {
            ... on Repository {
              name
              description
              url
              primaryLanguage { name }
            }
          }
        }
      }
    }
    """
    data = gh_graphql(query, {"login": USERNAME, "first": MAX_PINNED_FETCH})
    nodes = (((data.get("user") or {}).get("pinnedItems") or {}).get("nodes")) or []
    items = []
    for node in nodes:
        if not node or not node.get("name"):
            continue
        items.append({
            "name": node["name"],
            "url": node.get("url") or f"https://github.com/{USERNAME}/{node['name']}",
            "description": (node.get("description") or "No description provided.").strip(),
            "language": ((node.get("primaryLanguage") or {}).get("name")) or "Code",
        })
    if not items:
        raise RuntimeError("No pinned repositories returned")
    return items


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


def render_readme(items: list[dict]) -> str:
    rows = []
    for i in range(0, len(items), 3):
        chunk = items[i:i+3]
        cells = []
        for item in chunk:
            name = html.escape(item["name"])
            url = html.escape(item["url"], quote=True)
            desc = html.escape(short(item.get("description") or "No description provided.", 110))
            lang = html.escape(item.get("language") or "Code")
            cells.append(
                f'    <td width="33%" valign="top"><a href="{url}"><strong>{name}</strong></a><br />{desc}<br /><sub><code>{lang}</code></sub></td>'
            )
        while len(cells) < 3:
            cells.append('    <td width="33%" valign="top"></td>')
        rows.append("  <tr>\n" + "\n".join(cells) + "\n  </tr>")
    if not rows:
        rows.append('  <tr><td width="100%" valign="top">No pinned repositories available.</td></tr>')
    return "<table>\n" + "\n".join(rows) + "\n</table>"


def render_site(items: list[dict]) -> str:
    cards = []
    for item in items:
        name = html.escape(item["name"])
        url = html.escape(item["url"], quote=True)
        desc = html.escape(short(item.get("description") or "No description provided.", 150))
        lang = html.escape(item.get("language") or "Code")
        file_label = html.escape(item["name"].lower())
        cards.append(f"""      <article class="project-card pinned-card">
        <div class="project-bar">
          <div class="window-dots"><span></span><span></span><span></span></div>
          <p class="project-file">{file_label}</p>
          <span class="project-state state-active">Pinned</span>
        </div>
        <div class="project-body">
          <p class="project-type">GitHub pinned repository</p>
          <h3 class="project-name">{name}</h3>
          <p class="project-desc">{desc}</p>
          <div class="project-tags">
            <span>{lang}</span>
          </div>
          <div class="project-footer">
            <span class="project-meta">Selected project</span>
            <a class="project-link" href="{url}" target="_blank" rel="noopener noreferrer">View repository</a>
          </div>
        </div>
      </article>""")
    return "\n".join(cards)


def update_file(path: Path, start: str, end: str, block: str) -> bool:
    content = path.read_text(encoding="utf-8")
    updated = replace_block(content, start, end, block)
    if updated == content:
        return False
    path.write_text(updated, encoding="utf-8")
    return True


def main() -> int:
    try:
        items = fetch_pinned()
        source = "github"
    except Exception as exc:
        print(f"Pinned fetch failed: {exc}")
        readme = README_PATH.read_text(encoding="utf-8")
        site = INDEX_PATH.read_text(encoding="utf-8")
        has_readme = README_START in readme and README_END in readme and readme.split(README_START,1)[1].split(README_END,1)[0].strip()
        has_site = SITE_START in site and SITE_END in site and site.split(SITE_START,1)[1].split(SITE_END,1)[0].strip()
        if has_readme and has_site:
            print("Keeping existing pinned content.")
            return 0
        items = FALLBACK
        source = "fallback"

    readme_changed = update_file(README_PATH, README_START, README_END, render_readme(items))
    site_changed = update_file(INDEX_PATH, SITE_START, SITE_END, render_site(items))
    print(f"Pinned projects: {len(items)} ({source})")
    print("README updated." if readme_changed else "README already up to date.")
    print("index.html updated." if site_changed else "index.html already up to date.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
