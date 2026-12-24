#!/usr/bin/env python3
"""
Auto-updates the project list in README files by fetching all public repos
from the GitHub API. Repos are grouped by CATEGORIES (anything not listed lands
in "More projects", so a new repo is never dropped), archived repos fold into a
collapsed section, and a repo's GitHub "homepage" becomes a live-site link.
Descriptions from the API take priority; CUSTOM_DESCRIPTIONS below are used as
fallback for repos with no GitHub description.

Usage:
    GITHUB_TOKEN=<token> python3 scripts/update_readme.py
"""

import json
import os
import re
import sys
import urllib.request
from urllib.error import HTTPError

ORG = "Aswincloud"
EXCLUDE = {".github"}

MARKER_START = "<!-- REPOS_START -->"
MARKER_END = "<!-- REPOS_END -->"

# Repos shown first, in this order. Anything not listed here follows alphabetically.
PINNED_ORDER = [
    "ttperf",
    "ttnn-performance-dashboard",
    "portfolio",
    "whatsapp_bot",
    "3d_printing",
    "AiBuddy",
]

# Sections, in display order. A repo in none of them goes to OTHER_TITLE.
CATEGORIES = [
    ("⚡ Tenstorrent performance tooling",
     ["ttperf", "ttnn-performance-dashboard", "ttnn-ops-coverage", "ttnn-web-calculator"]),
    ("☁️ Products on Cloudflare",
     ["shiptrack", "flaredesk", "3d_printing", "invoicer", "status-page", "chat"]),
    ("🛡️ Security & identity",
     ["token-broker", "pr-sentinel", "gh-org-guard", "auth", "keys"]),
    ("🛠️ Developer tools",
     ["pr-review-checker", "ghadiff"]),
    ("🤖 Bots & assistants",
     ["whatsapp_bot", "AiBuddy", "ig-voice-reply", "tg-torrent", "word-game-bot"]),
    ("🧰 Personal & shop tools",
     ["portfolio", "resume", "blog", "awb"]),
]
OTHER_TITLE = "🧪 More projects"

# A homepage pointing at the org's root site isn't a project's own live site.
GENERIC_HOMEPAGES = {"https://aswincloud.com", "https://www.aswincloud.com"}

# Fallback descriptions when GitHub API returns none.
CUSTOM_DESCRIPTIONS = {
    "3d_printing": "3D print portfolio and showcase site — custom figurines, decor, and art pieces. Orders via DM",
    "AiBuddy": "AI-powered chatbot for Microsoft Teams — brings conversational AI into team channels and group chats",
    "whatsapp_bot": "WhatsApp AI assistant bot powered by Claude — conversational AI for everyday use",
    "cheap-domain": "Get a custom subdomain under aswincloud.com for just ₹20/month",
}

SCRIPT_DIR = os.path.dirname(os.path.realpath(__file__))
README_FILES = [
    os.path.join(SCRIPT_DIR, "..", "profile", "README.md"),
    os.path.join(SCRIPT_DIR, "..", "README.md"),
]


def fetch_repos(token=None):
    """Return all public, non-fork repos for the org."""
    repos = []
    page = 1
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "update-readme-bot",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    while True:
        url = (
            f"https://api.github.com/orgs/{ORG}/repos"
            f"?type=public&per_page=100&page={page}"
        )
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req) as resp:
                data = json.loads(resp.read())
        except HTTPError as exc:
            print(f"GitHub API error: {exc.code} {exc.reason}", file=sys.stderr)
            sys.exit(1)

        if not data:
            break
        repos.extend(data)
        page += 1

    return [r for r in repos if not r["fork"] and r["name"] not in EXCLUDE]


def sort_repos(repos):
    """Sort: pinned in order first, then rest alphabetically."""
    pinned_index = {name: i for i, name in enumerate(PINNED_ORDER)}
    pinned = sorted(
        [r for r in repos if r["name"] in pinned_index],
        key=lambda r: pinned_index[r["name"]],
    )
    rest = sorted(
        [r for r in repos if r["name"] not in pinned_index],
        key=lambda r: r["name"].lower(),
    )
    return pinned + rest


def _cell(text):
    """Make text safe inside a Markdown table cell."""
    return text.replace("|", "\\|").replace("\n", " ").strip()


def _row(repo):
    name = repo["name"]
    url = repo["html_url"]
    desc = _cell((repo.get("description") or "").strip()) or CUSTOM_DESCRIPTIONS.get(name, "–")
    lang = repo.get("language") or "–"
    stars = repo.get("stargazers_count", 0)
    home = (repo.get("homepage") or "").strip().rstrip("/")
    name_cell = f"[**{name}**]({url})"
    if home.startswith("https://") and home not in GENERIC_HOMEPAGES:
        name_cell += f" · [🌐 live]({home})"
    return f"| {name_cell} | {desc} | {lang} | {f'⭐ {stars}' if stars else ''} |"


def _table(repos):
    head = ["| Project | What it does | Stack | Stars |", "|---|---|---|:-:|"]
    return "\n".join(head + [_row(r) for r in repos])


def build_table(repos):
    """Build the generated Markdown block: a summary line, one table per
    category (repos keep their sort order within it), then archived repos in a
    collapsed section."""
    live = [r for r in repos if not r.get("archived", False)]
    archived = [r for r in repos if r.get("archived", False)]
    placed = set()
    sections = []
    for title, names in CATEGORIES:
        members = [r for r in live if r["name"] in names]
        if members:
            sections.append((title, members))
            placed.update(r["name"] for r in members)
    others = [r for r in live if r["name"] not in placed]
    if others:
        sections.append((OTHER_TITLE, others))

    stars = sum(r.get("stargazers_count", 0) for r in live)
    out = [f"**{len(live)} public projects** across {len(sections)} areas · "
           f"⭐ {stars} stars · refreshed daily by "
           "[`update-readme`](https://github.com/Aswincloud/.github/actions/workflows/update-readme.yml)"]
    for title, members in sections:
        out += ["", f"### {title}", "", _table(members)]
    if archived:
        out += ["", f"<details><summary>🗄️ Archived ({len(archived)})</summary>", "",
                _table(archived), "", "</details>"]
    return "\n".join(out)


def replace_between_markers(content, table):
    new_block = f"{MARKER_START}\n{table}\n{MARKER_END}"
    pattern = re.compile(
        re.escape(MARKER_START) + ".*?" + re.escape(MARKER_END),
        re.DOTALL,
    )
    return pattern.sub(new_block, content)


def update_file(path, table):
    real_path = os.path.realpath(path)
    if not os.path.exists(real_path):
        print(f"File not found, skipping: {real_path}", file=sys.stderr)
        return False

    with open(real_path, encoding="utf-8") as fh:
        content = fh.read()

    if MARKER_START not in content or MARKER_END not in content:
        print(f"Skipping {real_path}: markers not found.", file=sys.stderr)
        return False

    new_content = replace_between_markers(content, table)
    if new_content == content:
        print(f"No changes: {real_path}")
        return False

    with open(real_path, "w", encoding="utf-8") as fh:
        fh.write(new_content)
    print(f"Updated: {real_path}")
    return True


def main():
    token = os.environ.get("GITHUB_TOKEN")
    repos = fetch_repos(token)
    sorted_repos = sort_repos(repos)
    table = build_table(sorted_repos)

    for path in README_FILES:
        update_file(path, table)


if __name__ == "__main__":
    main()
