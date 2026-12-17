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
LEFT = 26
RIGHT = WIDTH - LEFT
# Windows Terminal's stock Campbell color scheme.
BLUE = "#61D6D6"
TEXT = "#CCCCCC"
MUTED = "#A6A6A6"
BORDER = "#313131"
PROMPT = r"PS C:\Users\3spress0>"
COMMAND = "#F9F1A5"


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
    return (f'<text xml:space="preserve" x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}" {extra}>{esc(value)}</text>')


def group(key, y, height, parts):
    return [f'<g id="{key}" data-top="{y}" data-height="{height}">', *parts, '</g>']


def line(y):
    return f'<path d="M{LEFT} {y}H{RIGHT}" stroke="{BORDER}"/>'


def label(y, command, argument=""):
    return (f'<text x="{LEFT}" y="{y}" font-size="19" fill="{TEXT}" xml:space="preserve">'
            f'{esc(PROMPT)} <tspan fill="{COMMAND}">{esc(command)}</tspan>'
            f'<tspan fill="{MUTED}"> {esc(argument)}</tspan></text>')


def wrap_description(value, max_chars=83):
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
    height = 39 + 23 * len(lines)
    return [
        f'<a class="repo" href="{esc(url)}" target="_blank" rel="noopener">',
        f'<title>{esc(name)}</title>',
        f'<rect class="row-bg" x="{LEFT - 12}" y="{y - 24}" width="{RIGHT - LEFT + 24}" height="{height - 5}" rx="7" fill="transparent"/>',
        text(LEFT, y, title, 19, TEXT),
        text(RIGHT, y, meta, 17, MUTED, extra='text-anchor="end"'),
        *(text(LEFT + 23, y + 23 + i * 23, l, 18, MUTED) for i, l in enumerate(lines)),
        '</a>',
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
        '<style>.interactive a:focus-visible { outline: none } .interactive .repo:hover .row-bg, .interactive .repo:focus-visible .row-bg { fill: #262626 } .interactive .tab:hover .tab-bg, .interactive .tab:focus-visible .tab-bg { fill: #333333 } .interactive a:focus-visible rect { stroke: #61D6D6; stroke-width: 2 } .interactive .tab[aria-current="page"] .tab-bg { fill: #0C0C0C } .interactive .contact:hover text, .interactive .contact:focus-visible text { text-decoration: underline }</style>',
        '<rect width="100%" height="100%" rx="9" fill="#0C0C0C"/>',
        '<rect width="100%" height="54" rx="9" fill="#202020"/>',
        '<path d="M0 45h1040v9H0z" fill="#202020"/>',
        '<g font-family="Cascadia Mono, Consolas, monospace">',
    ]
    for i, key in enumerate(("overview", "projects", "about", "interests", "contact")):
        title = "PowerShell" if i == 0 else key.title()
        x = 10 + i * 145
        fill = "#0C0C0C" if i == 0 else "transparent"
        out.extend([
            f'<a class="tab" data-tab="{key}" href="#{key}" aria-label="{title}">',
            f'<path class="tab-bg" d="M{x} 54V23q0-7 7-7h126q7 0 7 7v31z" fill="{fill}"/>',
            f'<image aria-hidden="true" x="{x + 10}" y="28" width="22" height="14" href="{icon_uri}"/>',
            text(x + 40, 40, title, 16, "#F2F2F2", extra='font-family="Segoe UI, Arial, sans-serif"'),
            f'<path aria-hidden="true" d="M{x + 126} 31l7 7m0-7-7 7" stroke="#BCBCBC" fill="none"/>',
            '</a>',
        ])
    out += [
        '<g aria-hidden="true" fill="none" stroke="#CCCCCC" stroke-width="1.15">',
        '<path d="M758 29v12m-6-6h12m20-2 5 5 5-5"/>',
        '<path d="M903 34h10m34-5h10v10h-10zm43 0 10 10m0-10-10 10"/>',
        '</g>',
    ]
    top = 78
    out.extend(group("overview", top, 192, [
        label(top + 43, "Get-Content", r".\profile.txt"),
        text(LEFT, top + 12, "PowerShell 7.7.1", 19, TEXT, extra='data-startup="true"'),
        text(LEFT, top + 82, "Name      : espress0", 19, TEXT),
        text(LEFT, top + 105, "Focus     : Networking, embedded systems and automation", 19, TEXT),
        text(LEFT, top + 128, f"Projects  : {len(repos)} repositories / {stars} stars", 19, TEXT),
        text(LEFT, top + 151, f"Languages : {language_summary}", 19, TEXT),
    ]))
    top += 192
    y = top + 83
    project_parts = [
        label(top + 12, "Get-Content", r".\projects.txt"),
        text(LEFT, top + 48, "Name", 19, TEXT),
        text(RIGHT, top + 48, "Language / Updated", 17, TEXT, extra='text-anchor="end"'),
        text(LEFT, top + 69, "----", 19, TEXT),
        text(RIGHT, top + 69, "------------------", 17, TEXT, extra='text-anchor="end"'),
    ]
    y += 14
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
        label(top + 14, "Get-Content", r".\about.txt"),
        text(LEFT, top + 51, "What I build", 19, TEXT),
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
        label(top + 14, "Get-Content", r".\interests.txt"),
        text(LEFT, top + 48, "Networking  /  Cybersecurity  /  Systems engineering  /  Automation", 20, TEXT),
        line(top + 80),
    ]))
    top += 103
    out.extend(group("contact", top, 125, [
        label(top + 14, "Get-Content", r".\contact.txt"),
        f'<a class="contact" href="https://github.com/{USERNAME}" target="_blank" rel="noopener">',
        text(LEFT, top + 48, "GitHub", 20, BLUE, "600"), '</a>',
        '<a class="contact" href="https://idi-official.pages.dev/members/3spress0/" target="_blank" rel="noopener">',
        text(LEFT + 141, top + 48, "International Duck portfolio", 20, BLUE, "600"), '</a>',
        text(LEFT, top + 97, PROMPT, 19, TEXT),
        f'<rect x="{LEFT + 241}" y="{top + 83}" width="2" height="18" fill="#FFFFFF"/>',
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
