#!/usr/bin/env python3
"""Fetch public repositories for 3spress0 and regenerate the Projects table in README.md (HTML).

Uses only the Python standard library. Handles pagination, includes forks and
archived repositories, and only returns public repositories (unauthenticated
API responses never include private repositories; private flag is also checked).

Usage:
    python3 scripts/update_readme.py

Environment:
    GITHUB_TOKEN (optional) - if set, sent as Bearer token to raise rate limits.
"""
import html
import json
import os
import sys
import urllib.request
import urllib.error

USERNAME = "3spress0"
README_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "README.md")
START_MARKER = "<!-- REPOS:START -->"
END_MARKER = "<!-- REPOS:END -->"
API_BASE = f"https://api.github.com/users/{USERNAME}/repos"


def fetch_repos():
    repos = []
    page = 1
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    while True:
        url = f"{API_BASE}?per_page=100&page={page}"
        req = urllib.request.Request(url)
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("User-Agent", "3spress0-profile-updater")
        if token:
            req.add_header("Authorization", f"Bearer {token}")
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            print(f"GitHub API error {e.code} for {url}: {e.reason}", file=sys.stderr)
            sys.exit(1)
        except urllib.error.URLError as e:
            print(f"Network error fetching {url}: {e.reason}", file=sys.stderr)
            sys.exit(1)
        if not isinstance(data, list):
            print(f"Unexpected API response for {url}", file=sys.stderr)
            sys.exit(1)
        if not data:
            break
        repos.extend(data)
        if len(data) < 100:
            break
        page += 1
    # Only public repositories. The API already excludes private for
    # unauthenticated requests, but filter explicitly for safety.
    repos = [r for r in repos if not r.get("private", False)]
    # Sort by most recently updated first.
    repos.sort(key=lambda r: r.get("updated_at", ""), reverse=True)
    return repos


def clean(text):
    if text is None:
        return ""
    return html.escape(" ".join(str(text).split()), quote=True)


def build_table(repos):
    lines = []
    lines.append("<table>")
    lines.append("  <thead>")
    lines.append('    <tr><th align="left">Repository</th><th align="left">Description</th>'
                 '<th align="left">Language</th><th align="left">Updated</th></tr>')
    lines.append("  </thead>")
    lines.append("  <tbody>")
    if not repos:
        lines.append('    <tr><td colspan="4">No public repositories found.</td></tr>')
    for r in repos:
        name = clean(r.get("name", ""))
        url = html.escape(r.get("html_url", f"https://github.com/{USERNAME}/{name}"), quote=True)
        desc = clean(r.get("description")) or "No description provided."
        lang = clean(r.get("language")) or "Unknown"
        updated = clean((r.get("updated_at") or "")[:10]) or "Unknown"
        tags = []
        if r.get("fork"):
            tags.append("fork")
        if r.get("archived"):
            tags.append("archived")
        label = name
        if tags:
            label = f"{name} ({', '.join(tags)})"
        lines.append(f'    <tr><td><a href="{url}">{label}</a></td><td>{desc}</td>'
                     f'<td>{lang}</td><td>{updated}</td></tr>')
    lines.append("  </tbody>")
    lines.append("</table>")
    return "\n".join(lines)


def update_readme(repos):
    if not os.path.exists(README_PATH):
        print(f"README not found at {README_PATH}", file=sys.stderr)
        sys.exit(1)
    with open(README_PATH, "r", encoding="utf-8") as f:
        content = f.read()
    table = build_table(repos)
    if START_MARKER in content and END_MARKER in content:
        start = content.index(START_MARKER) + len(START_MARKER)
        end = content.index(END_MARKER)
        new_content = content[:start] + "\n" + table + "\n" + content[end:]
    else:
        # Append a Projects section if markers are missing.
        new_content = content.rstrip() + "\n\n<h2>Projects</h2>\n\n"
        new_content += START_MARKER + "\n" + table + "\n" + END_MARKER + "\n"
    if new_content != content:
        with open(README_PATH, "w", encoding="utf-8") as f:
            f.write(new_content)
        print(f"README updated with {len(repos)} repositories.")
    else:
        print(f"README already up to date ({len(repos)} repositories).")


def main():
    repos = fetch_repos()
    print(f"Fetched {len(repos)} public repositories for {USERNAME}.")
    update_readme(repos)


if __name__ == "__main__":
    main()
