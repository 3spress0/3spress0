#!/usr/bin/env python3
"""Render assets/readme-terminal.png: a Windows Terminal style window for the README.

GitHub strips <style> blocks and style attributes from README HTML, so the dark
terminal background, title bar and tabs are drawn into a PNG here. The real
profile text stays in README.md as HTML.

Requires: playwright with chromium (python3 -m playwright install chromium).
Run:      python3 scripts/render_terminal.py
"""
import base64
import os

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICON = os.path.join(ROOT, "assets", "powershell-icon.png")
OUT = os.path.join(ROOT, "assets", "readme-terminal.png")

with open(ICON, "rb") as f:
    ICON_URI = "data:image/png;base64," + base64.b64encode(f.read()).decode()

TABS = ["Overview", "Projects", "About", "Interests", "Contact"]
tabs_html = "".join(
    f'<div class="tab{" active" if i == 0 else ""}"><img src="{ICON_URI}"><span>{t}</span><b>x</b></div>'
    for i, t in enumerate(TABS)
)

HTML = f"""<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;background:transparent}}
.window{{width:1100px;height:400px;background:#0C0C0C;border:1px solid #3A3A3A;border-radius:8px;overflow:hidden;
  font-family:"Cascadia Mono",Consolas,"DejaVu Sans Mono",monospace;display:flex;flex-direction:column}}
.titlebar{{height:48px;background:#2B2B2B;display:flex;justify-content:space-between;align-items:flex-end}}
.tabs{{display:flex;align-items:flex-end;gap:4px;padding-left:10px}}
.tab{{width:176px;height:36px;flex:0 0 176px;display:flex;align-items:center;gap:8px;padding:0 12px;box-sizing:border-box;
  background:#1E1E1E;color:#F3F3F3;font-family:"Segoe UI",Arial,"DejaVu Sans",sans-serif;font-size:13px;border-radius:8px 8px 0 0}}
.tab.active{{background:#0C0C0C}}
.tab img{{width:20px;height:20px}}
.tab span{{flex:1}}
.tab b{{font-weight:normal;color:#9E9E9E;font-size:14px}}
.win{{display:flex;height:36px;color:#F3F3F3;font-family:"Segoe UI",Arial,sans-serif;font-size:13px}}
.win div{{width:46px;display:flex;align-items:center;justify-content:center}}
.body{{flex:1;padding:14px 18px;color:#CCCCCC;font-size:17px;line-height:1.55;white-space:pre}}
.w{{color:#F3F3F3}} .m{{color:#9E9E9E}} .c{{color:#4CC2FF}}
.cur{{display:inline-block;width:10px;height:19px;background:#F3F3F3;vertical-align:-3px}}
</style></head><body>
<div class="window">
  <div class="titlebar">
    <div class="tabs">{tabs_html}</div>
    <div class="win"><div>-</div><div><span style="display:block;width:10px;height:10px;border:1px solid #F3F3F3"></span></div><div>x</div></div>
  </div>
  <div class="body"><span class="w">PowerShell 7.7.1</span>
<span class="w">PS C:\\Users\\3spress0&gt; Get-Profile</span>

<span class="w">espress0</span>
<span class="m">Focus      </span>networking, security research, systems automation
<span class="m">Languages  </span>Python, Shell, JavaScript, C
<span class="m">Interests  </span>cybersecurity, networking, systems engineering,
           programming, automation
<span class="m">GitHub     </span><span class="c">https://github.com/3spress0</span>

<span class="w">PS C:\\Users\\3spress0&gt;</span> <span class="cur"></span></div>
</div>
</body></html>"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1102, "height": 402}, device_scale_factor=2)
    page.set_content(HTML)
    page.locator(".window").screenshot(path=OUT)
    browser.close()
print(f"saved {OUT}")
