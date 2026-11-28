#!/usr/bin/env python3
"""Draw entry.png for news-image-20261128: one newspaper front page summing up
Saturday 28 November 2026 in six verified stories. Output: 1024x1024 PNG.
Run: python3 draw.py  (writes entry.png next to this file)"""

import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)      # warm off-white
INK = (26, 26, 26)
RED = (178, 34, 34)
NAVY = (24, 52, 96)
WHITE = (255, 255, 255)
CARD = (255, 255, 255)
BORDER = (180, 172, 150)

BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

def font(path, size):
    return ImageFont.truetype(path, size)

def wrap(draw, text, fnt, max_w):
    """Greedy word wrap, returns list of lines."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def fit_lines(draw, text, fnt, max_w, max_lines=2):
    """Prefer one line: shrink the font (down to 24) before wrapping to 2 lines."""
    size = fnt.size
    while size > 24:
        f = font(BOLD if fnt is font_bold else REG, size)
        if len(wrap(draw, text, f, max_w)) <= 1:
            return f, wrap(draw, text, f, max_w)
        size -= 2
    f = font(BOLD if fnt is font_bold else REG, size)
    return f, wrap(draw, text, f, max_w)

# --- canvas ---
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# --- masthead ---
d.rectangle([0, 0, W, 8], fill=RED)
f_mast = font(BOLD, 34)
mast = "THE WORLD IN ONE DAY"
d.text(((W - d.textlength(mast, font=f_mast)) / 2, 26), mast, font=f_mast, fill=NAVY)

f_date = font(BOLD, 88)
date = "28 NOVEMBER 2026"
d.text(((W - d.textlength(date, font=f_date)) / 2, 66), date, font=f_date, fill=INK)

f_sub = font(REG, 30)
sub = "Saturday  ·  Six stories from around the globe"
d.text(((W - d.textlength(sub, font=f_sub)) / 2, 158), sub, font=f_sub, fill=(90, 84, 70))
d.line([36, 200, W - 36, 200], fill=INK, width=3)

# --- story cards: 2 cols x 3 rows ---
stories = [
    dict(tag="ASIA · POLITICS", color=(24, 90, 120), icon="vote",
         head="TAIWAN VOTES",
         cap="Elections held under Chinese pressure"),
    dict(tag="ASIA · DISASTER", color=(196, 90, 20), icon="blast",
         head="BLAST BESIDE AFGHAN SCHOOL",
         cap="7 killed, 90 hurt in Kunar depot blast"),
    dict(tag="MIDDLE EAST · CONFLICT", color=(24, 52, 96), icon="ship",
         head="U.S. STOPS SHIP AT IRAN BLOCKADE",
         cap="Pacific Archer disabled off Oman"),
    dict(tag="EUROPE · WAR", color=(58, 58, 74), icon="drone",
         head="RECORD DRONE NIGHT OVER UKRAINE",
         cap="Russia says 1,246 drones downed"),
    dict(tag="AFRICA · JUSTICE", color=(110, 70, 30), icon="scales",
         head="KENYA CULT LEADER GUILTY",
         cap="Mackenzie convicted over 123 deaths"),
    dict(tag="ECONOMY · MARKETS", color=(24, 120, 60), icon="chart",
         head="STOCKS REBOUND",
         cap="S&P 500 up 1.6%, best week in a year"),
]

MX, MY = 36, 214
CW, CH = 460, 248
GX, GY = 28, 18
ICON_H = 118

def burst(cx, cy, r1, r2, n, fill, outline=None):
    pts = []
    for i in range(n * 2):
        r = r1 if i % 2 == 0 else r2
        a = math.pi * i / n - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=fill, outline=outline)

def draw_icon(kind, x0, y0, w, h, color):
    cx, cy = x0 + w // 2, y0 + h // 2
    if kind == "vote":
        # ballot box with a checked ballot
        d.rectangle([cx - 62, cy - 18, cx + 62, cy + 48], fill=color)
        d.rectangle([cx - 62, cy - 18, cx + 62, cy - 2], fill=(255, 255, 255))
        d.rectangle([cx - 30, cy - 26, cx + 30, cy - 18], fill=INK)
        # ballot paper rising out of the slot
        d.polygon([(cx - 34, cy - 24), (cx + 26, cy - 52), (cx + 46, cy - 40), (cx + 6, cy - 12)], fill=WHITE, outline=INK)
        d.line([cx - 18, cy - 34, cx - 6, cy - 24, cx + 22, cy - 44], fill=RED, width=6)
    elif kind == "blast":
        # schoolhouse with an explosion burst behind it
        burst(cx + 52, cy - 22, 52, 30, 9, (255, 170, 30))
        burst(cx + 52, cy - 22, 34, 20, 9, (255, 220, 90))
        d.polygon([(cx - 95, cy - 6), (cx - 40, cy - 46), (cx + 15, cy - 6)], fill=(150, 40, 30))
        d.rectangle([cx - 88, cy - 6, cx + 8, cy + 48], fill=(240, 225, 200), outline=INK)
        d.rectangle([cx - 52, cy + 14, cx - 28, cy + 48], fill=(120, 70, 40))
        d.rectangle([cx - 76, cy + 6, cx - 58, cy + 24], fill=(140, 180, 210), outline=INK)
        d.rectangle([cx - 12, cy + 6, cx + 2, cy + 24], fill=(140, 180, 210), outline=INK)
    elif kind == "ship":
        # sea, cargo ship, red prohibition ring
        d.rectangle([x0, y0 + 78, x0 + w, y0 + h], fill=(120, 180, 220))
        for wx in range(0, w, 46):
            d.arc([x0 + wx, y0 + 82, x0 + wx + 44, y0 + 102], 0, 180, fill=WHITE, width=4)
        d.polygon([(cx - 95, cy + 18), (cx + 95, cy + 18), (cx + 78, cy + 44), (cx - 78, cy + 44)], fill=(40, 40, 50))
        d.rectangle([cx - 70, cy - 22, cx - 20, cy + 18], fill=(200, 60, 50))
        d.rectangle([cx - 12, cy - 22, cx + 38, cy + 18], fill=(240, 200, 60))
        d.rectangle([cx + 46, cy - 22, cx + 88, cy + 18], fill=(60, 140, 90))
        d.rectangle([cx - 8, cy - 44, cx + 8, cy - 22], fill=(40, 40, 50))
        d.ellipse([cx - 92, cy - 56, cx + 92, cy + 40], outline=RED, width=9)
        d.line([cx - 64, cy - 38, cx + 64, cy + 22], fill=RED, width=9)
    elif kind == "drone":
        # night sky, stars, quadcopter drone
        for sx, sy in [(30, 14), (90, 34), (390, 20), (430, 44), (330, 12), (150, 10), (250, 40)]:
            d.ellipse([x0 + sx, y0 + sy, x0 + sx + 5, y0 + sy + 5], fill=(255, 230, 150))
        d.line([cx - 70, cy - 6, cx + 70, cy - 6], fill=(200, 200, 210), width=5)
        d.ellipse([cx - 88, cy - 16, cx - 52, cy + 4], outline=(200, 200, 210), width=4)
        d.ellipse([cx + 52, cy - 16, cx + 88, cy + 4], outline=(200, 200, 210), width=4)
        d.ellipse([cx - 18, cy - 16, cx + 18, cy + 16], fill=(220, 220, 230))
        d.ellipse([cx - 8, cy - 6, cx + 8, cy + 6], fill=RED)
        d.line([cx - 14, cy + 16, cx - 26, cy + 34], fill=(200, 200, 210), width=4)
        d.line([cx + 14, cy + 16, cx + 26, cy + 34], fill=(200, 200, 210), width=4)
    elif kind == "scales":
        # scales of justice
        d.rectangle([cx - 4, cy - 52, cx + 4, cy + 48], fill=(60, 50, 40))
        d.line([cx - 78, cy - 40, cx + 78, cy - 40], fill=(60, 50, 40), width=6)
        d.ellipse([cx - 10, cy - 58, cx + 10, cy - 38], fill=(200, 170, 60), outline=INK)
        for s in (-1, 1):
            px = cx + s * 78
            d.line([px, cy - 40, px - 24, cy + 6], fill=(60, 50, 40), width=3)
            d.line([px, cy - 40, px + 24, cy + 6], fill=(60, 50, 40), width=3)
            d.pieslice([px - 26, cy + 2, px + 26, cy + 34], 0, 180, fill=(200, 170, 60), outline=INK)
        d.rectangle([cx - 56, cy + 48, cx + 56, cy + 56], fill=(60, 50, 40))
    elif kind == "chart":
        # rising market chart with arrow
        d.line([cx - 95, cy + 44, cx + 95, cy + 44], fill=INK, width=4)
        d.line([cx - 95, cy + 44, cx - 95, cy - 48], fill=INK, width=4)
        for bx, bh in [(-82, 26), (-52, 40), (-22, 34), (8, 52), (38, 66), (68, 84)]:
            d.rectangle([cx + bx, cy + 44 - bh, cx + bx + 20, cy + 44], fill=(60, 170, 90), outline=INK)
        d.line([cx - 92, cy + 8, cx - 40, cy - 16, cx + 10, cy - 26, cx + 88, cy - 52], fill=RED, width=6)
        d.polygon([(cx + 88, cy - 52), (cx + 62, cy - 52), (cx + 88, cy - 26)], fill=RED)

font_bold = font(BOLD, 34)
for i, s in enumerate(stories):
    col, row = i % 2, i // 2
    x0 = MX + col * (CW + GX)
    y0 = MY + row * (CH + GY)
    # card
    d.rectangle([x0, y0, x0 + CW, y0 + CH], fill=CARD, outline=BORDER, width=2)
    # pictogram zone
    d.rectangle([x0 + 2, y0 + 2, x0 + CW - 2, y0 + ICON_H], fill=s["color"])
    draw_icon(s["icon"], x0, y0, CW, ICON_H, s["color"])
    # tag chip
    f_tag = font(BOLD, 19)
    tw = d.textlength(s["tag"], font=f_tag)
    d.rectangle([x0 + 10, y0 + ICON_H - 30, x0 + 10 + tw + 16, y0 + ICON_H - 6], fill=(0, 0, 0))
    d.text((x0 + 18, y0 + ICON_H - 28), s["tag"], font=f_tag, fill=WHITE)
    # headline (up to 2 lines, shrunk to fit)
    f_head, head_lines = fit_lines(d, s["head"], font_bold, CW - 28, max_lines=2)
    hy = y0 + ICON_H + 14
    for line in head_lines:
        d.text((x0 + (CW - d.textlength(line, font=f_head)) / 2, hy), line, font=f_head, fill=INK)
        hy += f_head.size + 4
    # caption
    f_cap = font(REG, 24)
    cap_lines = wrap(d, s["cap"], f_cap, CW - 28)
    cy = hy + 4
    for line in cap_lines[:2]:
        d.text((x0 + (CW - d.textlength(line, font=f_cap)) / 2, cy), line, font=f_cap, fill=(70, 64, 54))
        cy += 28

# --- footer ---
f_foot = font(REG, 20)
foot = "Sources: AP · Reuters · BBC  —  28 November 2026"
d.text(((W - d.textlength(foot, font=f_foot)) / 2, H - 26), foot, font=f_foot, fill=(110, 104, 90))

img.save("entry.png", optimize=True)
print("saved entry.png", img.size)
