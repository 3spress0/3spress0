# Implementation notes

This repository contains the GitHub profile for `3spress0`:
https://github.com/3spress0/3spress0.

## Structure

- `README.md` - Profile README, written in HTML. The dark Windows Terminal
  window at the top is the image `assets/readme-terminal.svg`. Everything below
  it is real HTML text.
- `assets/readme-terminal.svg` - Static vector recreation of the Windows Terminal
  header used by the README. GitHub strips most CSS from README content, so the
  terminal title bar and tabs are rendered as an SVG.
- `scripts/render_terminal.py` - Generates the PNG version of the terminal
  header for local use. The README uses the separately committed SVG asset.
  The Projects table is generated between `<!-- REPOS:START -->` and
  `<!-- REPOS:END -->` by `scripts/update_readme.py`.
- `assets/powershell-icon.svg` - Vector PowerShell-style terminal icon used by
  the companion site.
- `scripts/update_readme.py` - Fetches public repositories from the GitHub
  API and regenerates the Projects table between markers in `README.md`.
- `scripts/generate_header.py` - Optional legacy generator for an earlier PNG
  header. Its generated PNG is not committed; the README uses the SVG asset.
- `.github/workflows/update-repos.yml` - Scheduled workflow that runs the
  update script and commits changes.
- `site/index.html` - Interactive companion website for GitHub Pages.
  Windows Terminal layout with working tabs, live repository loading and
  a simulated PowerShell prompt.
- `site/assets/powershell-icon.svg` - Icon copy for the companion site.

## README versus Pages

GitHub README files accept a subset of HTML and do not run JavaScript.
GitHub strips most CSS and JavaScript from README content. The static
terminal header is therefore an SVG, while the profile text and generated
repository table remain HTML. Interactive behaviour (tab switching, live API
loading, prompt simulation) is implemented in `site/index.html` and can be
published with GitHub Pages.

## Automatic updates

The workflow in `.github/workflows/update-repos.yml` runs daily at 06:00 UTC
and on manual dispatch. It checks out the repository, runs
`scripts/update_readme.py` with the built-in `GITHUB_TOKEN`, and commits
any changes to `README.md` as `github-actions[bot]`. Permissions are limited
to `contents: write`. No paid services are required.

The script uses only the Python standard library, handles API pagination,
includes forks and archived repositories, filters to public repositories
only, and handles empty descriptions and missing languages.

## Publishing the companion site

The profile README is published automatically by GitHub from the repository
root. To publish the interactive companion page, enable GitHub Pages in the
repository settings and select the `site` directory as the source. It loads
repositories live from the GitHub API and requires no build step.

## Limitations

- The README terminal header is a static SVG. Its tabs are not clickable, and the text
  inside it is not selectable or searchable. The same content appears as HTML
  below it. On phones the image is scaled down, so its text is small. Use the
  HTML sections or the Pages site to read it comfortably.
- The README was checked in a local Chromium render with a generic stylesheet,
  not GitHub's own renderer. Wide tables scroll horizontally on narrow screens
  under GitHub's table styles. This has not been checked on github.com.
- The Pages site depends on the unauthenticated GitHub API rate limit
  (60 requests per hour per IP). Normal browsing is well within that limit.
  If the limit is reached, the Projects tab shows an error message.
- Repository descriptions and languages come from GitHub. Empty values are
  shown as `No description provided.` and `Unknown` rather than hidden.
