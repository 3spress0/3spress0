#!/usr/bin/env python3
"""Generate assets/terminal-header.png - Windows Terminal header for README.
Draws a static Windows Terminal window with tabs. No external assets except
the PowerShell icon PNG. Run: python3 scripts/generate_header.py
"""
from PIL import Image, ImageDraw, ImageFont
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICON_PATH = os.path.join(ROOT, "assets", "powershell-icon.png")
OUT_PATH = os.path.join(ROOT, "assets", "terminal-header.png")

W, H = 1200, 360
BG = (12, 12, 12, 255)        # Windows Terminal default dark background
TITLE_BG = (43, 43, 43, 255)  # title bar
TAB_INACTIVE = (30, 30, 30, 255)
TAB_ACTIVE = (12, 12, 12, 255)
BORDER = (58, 58, 58, 255)
TEXT = (243, 243, 243, 255)
TEXT_DIM = (204, 204, 204, 255)
TEXT_MUTED = (160, 160, 160, 255)

SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()

def rounded_rect(draw, box, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

def main():
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Window body
    rounded_rect(draw, [0, 0, W - 1, H - 1], radius=12, fill=BG, outline=BORDER, width=1)
    # Title bar (clip top rounded corners by drawing rect over)
    draw.rectangle([0, 0, W, 52], fill=TITLE_BG)
    # Restore top rounded corners
    rounded_rect(draw, [0, 0, W - 1, 52], radius=12, fill=TITLE_BG)
    draw.rectangle([0, 26, W, 52], fill=TITLE_BG)

    tabs = ["Overview", "Projects", "About", "Interests", "Contact"]
    tab_w, tab_h, gap = 196, 40, 4
    x = 10
    y = 12
    f_tab = font(SANS, 15)

    # Load icon
    icon = None
    if os.path.exists(ICON_PATH):
        icon = Image.open(ICON_PATH).convert("RGBA")
        icon = icon.resize((20, 20), Image.LANCZOS)

    for i, name in enumerate(tabs):
        active = (i == 0)
        fill = TAB_ACTIVE if active else TAB_INACTIVE
        # Tab shape: rounded top corners only - approximate with rounded rect then cover bottom
        draw.rounded_rectangle([x, y, x + tab_w, y + tab_h], radius=8, fill=fill)
        draw.rectangle([x, y + tab_h - 8, x + tab_w, y + tab_h], fill=fill)
        tx = x + 12
        ty = y + 11
        if icon:
            img.paste(icon, (tx, ty), icon)
            tx += 28
        draw.text((tx, ty + 1), name, font=f_tab, fill=TEXT)
        # Close X
        draw.text((x + tab_w - 22, ty + 1), "x", font=f_tab, fill=TEXT_MUTED)
        x += tab_w + gap

    # Window controls (top right)
    f_win = font(SANS, 14)
    cx = W - 150
    cy = 16
    draw.text((cx, cy), "-", font=f_win, fill=TEXT)
    draw.rectangle([cx + 46, cy + 2, cx + 56, cy + 12], outline=TEXT, width=1)
    draw.text((cx + 92, cy), "x", font=f_win, fill=TEXT)

    # Terminal text
    f_mono = font(MONO, 17)
    f_mono_small = font(MONO, 15)
    lines = [
        ("PowerShell 7.7.1", TEXT),
        ("PS C:\\Users\\3spress0> Get-Profile", TEXT_DIM),
        ("espress0 - networking, security research, systems automation", TEXT_MUTED),
    ]
    ly = 72
    for text, color in lines:
        draw.text((14, ly), text, font=f_mono, fill=color)
        ly += 28

    # Cursor block after prompt line (second line)
    # Prompt line is at y=100, approximate end x
    draw.rectangle([14 + 34 * 10, 100, 14 + 34 * 10 + 9, 118], fill=(255, 255, 255, 255))

    img.save(OUT_PATH, "PNG")
    print(f"saved {OUT_PATH} ({W}x{H})")

if __name__ == "__main__":
    main()
