#!/usr/bin/env python3
"""Generate the single-file SVG used as the 3spress0 GitHub profile."""
import base64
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
# Unmodified Microsoft PowerShell artwork; see the asset directory's trademark notice.
# https://github.com/PowerShell/PowerShell/blob/master/assets/README.md
POWERSHELL_ICON_PATH = os.path.join(ROOT, "assets", "powershell-fluent.svg")
API_URL = f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=updated"
WIDTH = 1040
LEFT = 42
RIGHT = WIDTH - LEFT
BLUE = "#8ed4ff"
TEXT = "#eef3fb"
MUTED = "#aab4c3"
BORDER = "#333c4b"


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


def text(x, y, value, size=20, color=MUTED, weight="400", extra=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}" {extra}>{esc(value)}</text>')


def group(key, y, height, parts):
    return [f'<g id="{key}" data-top="{y}" data-height="{height}">', *parts, '</g>']


def line(y):
    return f'<path d="M{LEFT} {y}H{RIGHT}" stroke="{BORDER}"/>'


def label(y, command):
    return text(LEFT, y, command, 18, BLUE, "600")


def wrap_description(value, max_chars=77):
    value = " ".join(str(value or "").split())
    return textwrap.wrap(value, width=max_chars, break_long_words=True, break_on_hyphens=False)


def render_repo(repo, y):
    name = repo.get("name") or "Unnamed repository"
    url = repo.get("html_url") or f"https://github.com/{USERNAME}/{name}"
    language = repo.get("language") or "Unspecified"
    date = (repo.get("updated_at") or "")[:10] or "Unknown"
    flags = [flag for flag in ("fork", "archived") if repo.get(flag)]
    meta = "  /  ".join([language, *flags, date])
    title = name if len(name) <= 48 else name[:45] + "..."
    lines = wrap_description(repo.get("description"))
    height = 54 + 24 * len(lines)
    return [
        f'<a class="repo" href="{esc(url)}" target="_blank" rel="noopener">',
        f'<title>{esc(name)}</title>',
        f'<rect class="row-bg" x="{LEFT - 12}" y="{y - 24}" width="{RIGHT - LEFT + 24}" height="{height - 5}" rx="7" fill="transparent"/>',
        text(LEFT, y, title, 22, BLUE, "600"),
        text(RIGHT, y, meta, 16, MUTED, extra='text-anchor="end"'),
        *(text(LEFT, y + 28 + i * 24, l, 18, TEXT) for i, l in enumerate(lines)),
        '</a>',
        line(y + height - 31),
    ], height


def render_svg(repos):
    repos = [r for r in repos if not r.get("private", False) and
             (r.get("name") or "").casefold() != USERNAME.casefold()]
    language_counts = {}
    for repo in repos:
        if language := repo.get("language"):
            language_counts[language] = language_counts.get(language, 0) + 1
    languages = sorted(language_counts, key=lambda n: (-language_counts[n], n.casefold()))
    language_summary = "  /  ".join(languages[:5]) or "Not specified"
    stars = sum(int(repo.get("stargazers_count") or 0) for repo in repos)
    with open(POWERSHELL_ICON_PATH, "rb") as icon:
        icon_uri = "data:image/svg+xml;base64," + base64.b64encode(icon.read()).decode("ascii")
    out = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="100" viewBox="0 0 {WIDTH} 100" role="img" aria-labelledby="profile-title profile-desc">',
        '<title id="profile-title">3spress0 | Windows Terminal</title>',
        '<desc id="profile-desc">A terminal-style developer profile with public repositories, background, interests and links.</desc>',
        '<style>.interactive a:focus-visible { outline: none } .interactive .repo:hover .row-bg, .interactive .repo:focus-visible .row-bg { fill: #202633 } .interactive .tab:hover .tab-bg, .interactive .tab:focus-visible .tab-bg { fill: #333a47 } .interactive a:focus-visible rect { stroke: #8ed4ff; stroke-width: 2 } .interactive .tab[aria-current="page"] .tab-bg { fill: #161a23 } .interactive .tab[aria-current="page"] .tab-indicator { opacity: 1 } .interactive .contact:hover text, .interactive .contact:focus-visible text { text-decoration: underline }</style>',
        '<rect width="100%" height="100%" rx="14" fill="#161a23"/>',
        '<rect width="100%" height="64" rx="14" fill="#242a35"/>',
        '<path d="M0 50h1040v14H0z" fill="#242a35"/>',
        '<g font-family="Cascadia Mono, Consolas, monospace">',
    ]
    for i, title in enumerate(("Overview", "Projects", "About", "Interests", "Contact")):
        x = 14 + i * 146
        key = title.lower()
        fill = "#161a23" if i == 0 else "transparent"
        tab_icon = (f'<image aria-hidden="true" x="{x + 13}" y="29" width="23" height="16" href="{icon_uri}"/>' if i == 0 else "")
        out.extend([
            f'<a class="tab" data-tab="{key}" href="#{key}" aria-label="{title}">',
            f'<rect class="tab-bg" x="{x}" y="14" width="140" height="49" rx="7" fill="{fill}"/>',
            f'<path class="tab-indicator" d="M{x + 13} 61h114" stroke="{BLUE}" stroke-width="2" opacity="{1 if i == 0 else 0}"/>',
            tab_icon,
            text(x + (43 if i == 0 else 17), 43, title, 17, TEXT, "600", 'font-family="Segoe UI, Arial, sans-serif"'),
            '</a>',
        ])
    out += [
        '<g aria-hidden="true" fill="none" stroke="#aab4c3" stroke-width="1.35">',
        '<path d="M900 33h12m34-6h11v11h-11zm43 0 11 11m0-11-11 11"/>',
        '</g>',
        f'<path d="M0 64h1040" stroke="{BORDER}"/>',
    ]
    top = 96
    out.extend(group("overview", top, 246, [
        label(top + 14, r"PS C:\Users\3spress0> Get-Profile"),
        text(LEFT, top + 81, "espress0", 51, TEXT, "700"),
        text(LEFT, top + 119, "Networking, embedded connectivity and systems automation.", 22, TEXT),
        text(LEFT, top + 168, "Projects", 18, MUTED),
        text(LEFT + 137, top + 168, f"{len(repos):02d} repositories  /  {stars} stars", 18, TEXT),
        text(LEFT, top + 200, "Languages", 18, MUTED),
        text(LEFT + 137, top + 200, language_summary, 18, TEXT),
        line(top + 224),
    ]))
    top += 246
    y = top + 88
    project_parts = [
        label(top + 14, "> Get-Projects"),
        text(LEFT, top + 48, "Public repositories", 29, TEXT, "700"),
        text(RIGHT, top + 46, "Most recently updated first", 16, MUTED, extra='text-anchor="end"'),
        line(top + 56),
    ]
    for repo in repos:
        block, height = render_repo(repo, y)
        project_parts.extend(block)
        y += height
    if not repos:
        project_parts.append(text(LEFT, y, "No public repositories listed."))
        y += 38
    out.extend(group("projects", top, y - top + 18, project_parts))
    top = y + 18
    out.extend(group("about", top, 269, [
        label(top + 14, "> Get-About"),
        text(LEFT, top + 51, "What I build", 29, TEXT, "700"),
        text(LEFT, top + 86, "I build tools for Linux networks, small devices, and Windows desktops.", 20, TEXT),
        text(LEFT, top + 129, "ENRA", 18, BLUE, "600"),
        text(LEFT + 155, top + 129, "Turns a Linux PC into a segmented router or Wi-Fi access point.", 18, TEXT),
        text(LEFT, top + 163, "nus-server", 18, BLUE, "600"),
        text(LEFT + 155, top + 163, "Nordic UART over Bluetooth LE for Pico W and desktop Python.", 18, TEXT),
        text(LEFT, top + 197, "WARP Proxy", 18, BLUE, "600"),
        text(LEFT + 155, top + 197, "A Windows launcher with a local proxy backed by Cloudflare WARP.", 18, TEXT),
        line(top + 246),
    ]))
    top += 269
    out.extend(group("interests", top, 103, [
        label(top + 14, "> Get-Interests"),
        text(LEFT, top + 48, "Networking  /  Cybersecurity  /  Systems engineering  /  Automation", 20, TEXT),
        line(top + 80),
    ]))
    top += 103
    out.extend(group("contact", top, 125, [
        label(top + 14, "> Get-Contact"),
        f'<a class="contact" href="https://github.com/{USERNAME}" target="_blank" rel="noopener">',
        text(LEFT, top + 48, "GitHub", 20, BLUE, "600"), '</a>',
        '<a class="contact" href="https://idi-official.pages.dev/members/3spress0/" target="_blank" rel="noopener">',
        text(LEFT + 141, top + 48, "International Duck portfolio", 20, BLUE, "600"), '</a>',
        text(LEFT, top + 97, "PS >", 18, MUTED),
        f'<rect x="{LEFT + 54}" y="{top + 82}" width="9" height="17" rx="1" fill="{BLUE}"/>',
    ]))
    height = top + 125
    out[1] = out[1].replace('height="100"', f'height="{height}"').replace(f'0 0 {WIDTH} 100"', f'0 0 {WIDTH} {height}"')
    out.extend(['</g>', '</svg>'])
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
