#!/usr/bin/env python3
"""Generate the single-file SVG used as the 3spress0 GitHub profile."""
import html
import json
import os
import sys
import textwrap
import xml.etree.ElementTree as ET
import urllib.error
import urllib.request

USERNAME = "3spress0"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SVG_PATH = os.path.join(ROOT, "assets", "profile.svg")
API_URL = f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=updated"
WIDTH = 1440
LEFT = 76
RIGHT = 1364


def esc(value):
    return html.escape(str(value), quote=True)


def fetch_repos():
    repos = []
    page = 1
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    while True:
        url = API_URL + f"&page={page}"
        request = urllib.request.Request(url)
        request.add_header("Accept", "application/vnd.github+json")
        request.add_header("User-Agent", "3spress0-profile-svg")
        if token:
            request.add_header("Authorization", f"Bearer {token}")
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                batch = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            raise RuntimeError(f"GitHub API returned HTTP {error.code}: {error.reason}") from error
        except urllib.error.URLError as error:
            raise RuntimeError(f"Could not reach GitHub API: {error.reason}") from error
        if not isinstance(batch, list):
            raise RuntimeError("GitHub API returned an unexpected response")
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    repos = [repo for repo in repos if not repo.get("private", False)]
    repos.sort(key=lambda repo: repo.get("updated_at", ""), reverse=True)
    return repos


def text(x, y, value, size=19, color="#cccccc", weight="400", family="Cascadia Mono, Consolas, monospace", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
            f'font-weight="{weight}" fill="{color}" {extra}>{esc(value)}</text>')


def section_title(y, title):
    return "\n".join([
        text(LEFT, y, title.upper(), 34, "#4cc2ff", "700"),
        f'<line x1="{LEFT}" y1="{y + 16}" x2="{RIGHT}" y2="{y + 16}" stroke="#353535" stroke-width="1"/>'
    ])


def wrap_description(value, max_chars=88):
    value = " ".join(str(value or "No description provided.").split())
    return textwrap.wrap(value, width=max_chars, break_long_words=True, break_on_hyphens=False) or [""]


def render_repo(repo, y):
    name = repo.get("name") or "Unnamed repository"
    url = repo.get("html_url") or f"https://github.com/{USERNAME}/{name}"
    language = repo.get("language") or "Unknown"
    updated = (repo.get("updated_at") or "")[:10] or "Unknown"
    tags = []
    if repo.get("fork"):
        tags.append("fork")
    if repo.get("archived"):
        tags.append("archived")
    if tags:
        name += "  [" + ", ".join(tags) + "]"
    display_name = name if len(name) <= 48 else name[:45] + "..."
    lines = wrap_description(repo.get("description"))
    out = [f'<a href="{esc(url)}" target="_blank"><title>{esc(name)}</title>',
           text(LEFT, y, display_name, 27, "#4cc2ff", "600"),
           '</a>',
           text(925, y, language, 22, "#9e9e9e"),
           text(1175, y, updated, 22, "#9e9e9e")]
    for index, line in enumerate(lines):
        out.append(text(LEFT + 18, y + 36 + index * 32, line, 24, "#b0b0b0"))
    height = 36 + len(lines) * 32 + 18
    out.append(f'<line x1="{LEFT + 18}" y1="{y + height - 5}" x2="{RIGHT}" y2="{y + height - 5}" stroke="#252525" stroke-width="1"/>')
    return "\n".join(out), height


def render_svg(repos):
    repos = [repo for repo in repos if not repo.get("private", False) and (repo.get("name") or "").casefold() != USERNAME.casefold()]
    language_counts = {}
    for repo in repos:
        language = repo.get("language")
        if language:
            language_counts[language] = language_counts.get(language, 0) + 1
    languages = sorted(language_counts.items(), key=lambda item: (-item[1], item[0].casefold()))
    language_summary = "  /  ".join(name for name, _ in languages[:5]) or "Not specified"
    total_stars = sum(int(repo.get("stargazers_count") or 0) for repo in repos)
    fork_count = sum(1 for repo in repos if repo.get("fork"))
    archived_count = sum(1 for repo in repos if repo.get("archived"))
    out = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="100" viewBox="0 0 1440 100" role="img" aria-labelledby="title desc">',
        '<title id="title">3spress0 - GitHub profile</title>',
        '<desc id="desc">Complete developer profile inside a Windows Terminal-style window, including overview, public projects, about, interests and contact.</desc>',
        '<rect width="100%" height="100%" fill="#050607"/>',
        '<rect x="25" y="25" width="1390" height="82" rx="13" fill="#242424"/>',
        '<rect x="25" y="80" width="1390" height="28" fill="#242424"/>',
    ]
    tab_x = 42
    for index, label in enumerate(["Overview", "Projects", "About", "Interests", "Contact"]):
        fill = "#0c0c0c" if index == 0 else "#1b1b1b"
        out.append(f'<rect x="{tab_x}" y="43" width="220" height="64" rx="10" fill="{fill}"/>')
        out.append(f'<path d="M {tab_x + 23} 68 l 13 -10 l -13 -10 M {tab_x + 36} 68 h 10" fill="none" stroke="#f3f3f3" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
        out.append(text(tab_x + 58, 76, label, 22, "#f3f3f3", "500", "Segoe UI, Arial, sans-serif"))
        out.append(text(tab_x + 197, 76, "x", 20, "#9e9e9e", "400", "Segoe UI, Arial, sans-serif"))
        tab_x += 228
    out.extend([
        text(1292, 70, "-", 24, "#f3f3f3", "400", "Segoe UI, Arial, sans-serif"),
        '<rect x="1332" y="54" width="16" height="16" fill="none" stroke="#f3f3f3" stroke-width="1.5"/>',
        text(1370, 70, "x", 20, "#f3f3f3", "400", "Segoe UI, Arial, sans-serif"),
        '<rect x="25" y="108" width="1390" height="1" fill="#444444"/>',
    ])
    y = 172
    out.extend([
        text(LEFT, y, "PowerShell 7.7.1", 25, "#9e9e9e"),
        text(LEFT, y + 42, r"PS C:\Users\3spress0> Get-Profile", 28, "#f3f3f3"),
        text(LEFT, y + 105, "espress0", 45, "#f3f3f3", "700"),
        text(LEFT, y + 145, "Networking, security research and systems automation.", 26, "#cccccc"),
        text(LEFT, y + 185, "I build practical tools where networking, scripting and automation meet.", 24, "#b0b0b0"),
        text(LEFT, y + 220, "Focus", 22, "#9e9e9e"),
        text(LEFT + 170, y + 220, "networking  /  security research  /  systems automation", 24, "#cccccc"),
        text(LEFT, y + 252, "Languages", 22, "#9e9e9e"),
        text(LEFT + 170, y + 252, language_summary, 24, "#cccccc"),
        text(LEFT, y + 284, "Profile", 22, "#9e9e9e"),
        text(LEFT + 170, y + 284, "Network routing, browser privacy, embedded connectivity and security tooling.", 24, "#cccccc"),
        text(LEFT, y + 316, "GitHub", 22, "#9e9e9e"),
        text(LEFT + 170, y + 316, f"{len(repos)} projects  /  {total_stars} stars  /  {fork_count} forks  /  {archived_count} archived", 22, "#cccccc"),
    ])
    y += 350
    out.append(section_title(y, "Projects"))
    y += 52
    out.extend([
        text(LEFT, y, f"{len(repos)} public projects  /  includes forks and archived projects  /  sorted by last update", 22, "#9e9e9e"),
        text(LEFT, y + 38, "Repository", 19, "#777777", "600"),
        text(925, y + 38, "Language", 19, "#777777", "600"),
        text(1175, y + 38, "Updated", 19, "#777777", "600"),
        f'<line x1="{LEFT}" y1="{y + 48}" x2="{RIGHT}" y2="{y + 48}" stroke="#454545" stroke-width="1"/>'
    ])
    y += 78
    for repo in repos:
        block, height = render_repo(repo, y)
        out.append(block)
        y += height
    y += 22
    out.append(section_title(y, "About"))
    y += 55
    about_lines = [
        "I work on practical systems projects where networking, scripting and automation meet.",
        "Recent work includes a Linux-based routing setup, a Firefox extension for fingerprinting",
        "resistance, tooling for security research and WARP proxying, and embedded serial",
        "connectivity over Bluetooth.",
    ]
    for line in about_lines:
        out.append(text(LEFT, y, line, 24, "#cccccc"))
        y += 40
    y += 18
    out.append(section_title(y, "Interests"))
    y += 66
    interests = ["Cybersecurity", "Networking", "Systems engineering", "Programming", "Automation"]
    for index, interest in enumerate(interests):
        x = LEFT + (index % 3) * 420
        row_y = y + (index // 3) * 50
        out.append('<circle cx="%s" cy="%s" r="4" fill="#4cc2ff"/>' % (x + 5, row_y - 6))
        out.append(text(x + 24, row_y, interest, 24, "#cccccc"))
    y += 130
    out.append(section_title(y, "Contact"))
    y += 60
    out.append(f'<a href="https://github.com/{USERNAME}" target="_blank">')
    out.append(text(LEFT, y, "GitHub", 24, "#9e9e9e"))
    out.append(text(LEFT + 170, y, "https://github.com/3spress0", 24, "#4cc2ff"))
    out.append('</a>')
    y += 36
    out.append('<a href="https://idi-official.pages.dev/members/3spress0/" target="_blank">')
    out.append(text(LEFT, y, "Website", 24, "#9e9e9e"))
    out.append(text(LEFT + 170, y, "https://idi-official.pages.dev/members/3spress0/", 24, "#4cc2ff"))
    out.append('</a>')
    y += 58
    out.extend([
        f'<line x1="{LEFT}" y1="{y}" x2="{RIGHT}" y2="{y}" stroke="#353535" stroke-width="1"/>',
        text(LEFT, y + 34, r"PS C:\Users\3spress0>", 22, "#f3f3f3"),
        '<rect x="333" y="%s" width="10" height="23" fill="#f3f3f3"/>' % (y + 14),
        text(RIGHT, y + 34, "PROFILE DATA REFRESHED AUTOMATICALLY", 18, "#666666", "400", "Cascadia Mono, Consolas, monospace", 'text-anchor="end"'),
    ])
    height = y + 78
    out[1] = out[1].replace('height="100" viewBox="0 0 1440 100"', f'height="{height}" viewBox="0 0 1440 {height}"')
    out.append(f'<rect x="24" y="24" width="1392" height="{height - 48}" rx="13" fill="none" stroke="#444444" stroke-width="2"/>')
    out.append('</svg>')
    return "\n".join(out) + "\n"


def main():
    try:
        repos = fetch_repos()
        if not repos:
            raise RuntimeError("The GitHub API returned no public repositories; refusing to overwrite the profile SVG")
        svg = render_svg(repos)
        ET.fromstring(svg)
        temp_path = SVG_PATH + ".tmp"
        try:
            with open(temp_path, "w", encoding="utf-8", newline="\n") as file:
                file.write(svg)
            os.replace(temp_path, SVG_PATH)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
        project_count = sum(1 for repo in repos if (repo.get("name") or "").casefold() != USERNAME.casefold())
        print(f"Updated {SVG_PATH} with {project_count} public projects.")
    except Exception as error:
        print(f"Profile update failed: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
