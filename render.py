"""Render the Sunday 6 December 2026 news image — "The Sunday Gazette".

A fresh identity, deliberately different from the Dec 4 navy broadsheet and
the Dec 5 green ledger: warm cream paper, deep teal + burnt orange, a
left-aligned masthead with the day number, a lead feature with a toll chart,
twelve cards in a two-column grid beside a tall map rail, a three-column
"also" index, and a date-check band. All facts come from stories.json,
verified against live sources on the morning of 6 December 2026.

Reads stories.json in this directory and draws a 1024x1024 JPEG.
Deterministic: identical input always yields byte-identical output.
"""

import json
import math
import os

from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
PW, PH = 1024, 1024

# --- palette: warm cream paper, deep teal, burnt orange, brick red --------
PAPER = (247, 242, 231)
PANEL = (255, 253, 247)
INK = (31, 27, 22)
TEAL = (14, 79, 74)
TEALD = (9, 58, 54)
TEALP = (222, 236, 233)
ORANGE = (200, 80, 30)
ORANGEP = (250, 232, 218)
RED = (178, 32, 38)
GOLD = (178, 132, 32)
MUTE = (110, 104, 90)
RULE = (196, 188, 168)
FAINT = (226, 220, 202)
SEA = (213, 230, 234)
LAND = (232, 214, 176)
LANDLINE = (198, 176, 134)

TAGCOL = {
    "OFFICIAL": (31, 95, 208),
    "CONFIRMED": (30, 125, 50),
    "REPORTED": (194, 87, 11),
    "CLAIM": (178, 32, 38),
}


def _font(name, size):
    for cand in (
        f"/usr/share/fonts/truetype/noto/{name}",
        f"/usr/share/fonts/truetype/dejavu/{name}",
    ):
        if os.path.exists(cand):
            return ImageFont.truetype(cand, size)
    return ImageFont.load_default()


def fnt(kind, size):
    return _font(
        {
            "sans": "NotoSans-Regular.ttf",
            "sansb": "NotoSans-Bold.ttf",
            "serif": "NotoSerifDisplay-Regular.ttf",
            "serifb": "NotoSerifDisplay-Bold.ttf",
        }[kind],
        size,
    )


def wrap(d, text, font, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit(d, text, font, max_w, max_lines=2):
    """Wrap and truncate with an ellipsis only when text exceeds max_lines."""
    lines = wrap(d, text, font, max_w)
    if len(lines) <= max_lines:
        return lines
    lines = lines[:max_lines]
    while lines and d.textlength(lines[-1] + "…", font=font) > max_w:
        lines[-1] = lines[-1][:-1]
    if lines:
        lines[-1] += "…"
    return lines


def tag_pill(d, x_right, y, tag):
    """Status tag pill, right-aligned at x_right, fully inside the page."""
    col = TAGCOL[tag]
    font = fnt("sansb", 8)
    tw = d.textlength(tag, font=font)
    w = int(tw) + 12
    x0 = x_right - w
    d.rounded_rectangle([x0, y, x_right, y + 14], radius=7, fill=col)
    d.text((x0 + 6, y + 2.5), tag, font=font, fill=(255, 255, 255))
    return x0


def num_disc(d, cx, cy, r, n, fill=ORANGE, txt=(255, 255, 255)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline=(255, 255, 255), width=2)
    font = fnt("sansb", 11 if r >= 11 else 9)
    t = str(n)
    d.text((cx - d.textlength(t, font=font) / 2, cy - 7), t, font=font, fill=txt)


# --- flat drawn scenes (drawings, never photos) ---------------------------

def scene(d, x, y, w, h, kind):
    d.rectangle([x, y, x + w, y + h], fill=TEALP)
    cx, cy = x + w / 2, y + h / 2
    if kind == "ballot":
        d.rectangle([x + 12, y + 16, x + w - 12, y + h - 8], fill=(255, 255, 255), outline=INK, width=2)
        d.rectangle([x + 20, y + 10, x + w - 20, y + 16], fill=ORANGE)
        d.line([x + 18, y + 28, x + 24, y + 34, x + 34, y + 20], fill=TEAL, width=3)
        d.line([x + 20, y + 40, x + w - 20, y + 40], fill=FAINT, width=2)
    elif kind == "meeting":
        d.ellipse([x + 10, y + 8, x + 24, y + 22], fill=GOLD)
        d.ellipse([x + w - 24, y + 8, x + w - 10, y + 22], fill=TEAL)
        d.rectangle([x + 8, y + 24, x + 26, y + h - 8], fill=GOLD)
        d.rectangle([x + w - 26, y + 24, x + w - 8, y + h - 8], fill=TEAL)
        d.rectangle([x + 26, y + 30, x + w - 26, y + 36], fill=(255, 255, 255), outline=INK, width=1)
    elif kind == "racecar":
        d.polygon([(x + 8, y + h - 12), (x + 16, y + 16), (x + 30, y + 10), (x + 44, y + 18), (x + w - 8, y + 20), (x + w - 8, y + h - 12)], fill=RED)
        d.ellipse([x + 14, y + h - 16, x + 24, y + h - 6], fill=INK)
        d.ellipse([x + w - 26, y + h - 16, x + w - 16, y + h - 6], fill=INK)
        d.line([x + 4, y + 8, x + 12, y + 8], fill=ORANGE, width=2)
        d.line([x + 4, y + 14, x + 12, y + 14], fill=ORANGE, width=2)
    elif kind == "stadium":
        d.pieslice([x + 4, y + 2, x + w - 4, y + h - 4], 180, 360, fill=(255, 255, 255), outline=INK, width=2)
        for i in range(5):
            px = x + 10 + i * 9
            d.rectangle([px, y + 12, px + 5, y + 20], fill=TEAL)
        d.rectangle([x + 6, y + h - 14, x + w - 6, y + h - 6], fill=(120, 180, 90))
        d.line([x + 6, y + h - 10, x + w - 6, y + h - 10], fill=(255, 255, 255), width=1)
    elif kind == "concert":
        d.rectangle([x + 6, y + h - 12, x + w - 6, y + h - 6], fill=INK)
        d.ellipse([cx - 8, cy - 16, cx + 8, cy], fill=ORANGE)
        d.rectangle([cx - 2, cy, cx + 2, y + h - 12], fill=ORANGE)
        d.ellipse([x + 8, y + 8, x + 14, y + 14], fill=TEAL)
        d.ellipse([x + w - 14, y + 6, x + w - 8, y + 12], fill=RED)
    elif kind == "football":
        d.ellipse([x + 8, y + 12, x + w - 8, y + h - 12], fill=(140, 82, 40))
        d.line([cx - 12, cy, cx + 12, cy], fill=(255, 255, 255), width=2)
        for i in range(-2, 3):
            d.line([cx + i * 5, cy - 4, cx + i * 5, cy + 4], fill=(255, 255, 255), width=1)
    elif kind == "chess":
        s = 9
        for r in range(4):
            for c in range(4):
                col = (255, 255, 255) if (r + c) % 2 == 0 else INK
                d.rectangle([x + 8 + c * s, y + 6 + r * s, x + 8 + (c + 1) * s, y + 6 + (r + 1) * s], fill=col)
        d.ellipse([x + 12, y + 2, x + 20, y + 10], fill=RED)
        d.ellipse([x + w - 20, y + h - 12, x + w - 12, y + h - 4], fill=TEAL)
    elif kind == "conference":
        d.rectangle([x + 10, y + 12, x + w - 10, y + h - 8], fill=(255, 255, 255), outline=INK, width=2)
        d.polygon([(x + 6, y + 12), (cx, y + 2), (x + w - 6, y + 12)], fill=TEAL)
        for i in range(3):
            px = x + 16 + i * 12
            d.rectangle([px, y + 18, px + 5, y + h - 12], fill=GOLD)
    elif kind == "exam":
        d.rectangle([x + 14, y + 6, x + w - 14, y + h - 6], fill=(255, 255, 255), outline=INK, width=2)
        for i in range(3):
            d.line([x + 20, y + 14 + i * 8, x + w - 20, y + 14 + i * 8], fill=MUTE, width=1)
        d.line([x + 20, y + 36, x + 26, y + 42, x + 36, y + 28], fill=TEAL, width=3)
    elif kind == "cricket":
        d.line([x + 14, y + 8, x + 30, y + h - 10], fill=(160, 110, 60), width=5)
        d.ellipse([x + w - 22, y + 8, x + w - 10, y + 20], fill=RED)
        d.arc([x + 8, y + h - 22, x + 30, y + h - 2], 0, 180, fill=MUTE, width=2)
    elif kind == "memorial":
        d.rectangle([cx - 4, cy - 6, cx + 4, y + h - 8], fill=(255, 255, 255), outline=INK, width=1)
        d.ellipse([cx - 4, cy - 16, cx + 4, cy - 6], fill=ORANGE)
        d.ellipse([cx - 2, cy - 12, cx + 2, cy - 8], fill=GOLD)
        d.line([x + 8, y + h - 6, x + w - 8, y + h - 6], fill=INK, width=2)
    elif kind == "marathon":
        d.ellipse([cx - 4, cy - 16, cx + 4, cy - 8], fill=INK)
        d.line([cx, cy - 8, cx, cy + 6], fill=INK, width=3)
        d.line([cx, cy + 6, cx - 8, cy + 16], fill=INK, width=3)
        d.line([cx, cy + 6, cx + 8, cy + 14], fill=INK, width=3)
        d.line([cx, cy - 4, cx - 9, cy + 2], fill=INK, width=3)
        d.line([cx, cy - 4, cx + 9, cy - 10], fill=INK, width=3)
        d.line([x + 6, y + h - 6, x + w - 6, y + h - 6], fill=ORANGE, width=2)


# --- simplified world map (rough equirectangular continents) --------------

CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70), (-75, 62), (-60, 55), (-55, 47), (-70, 44), (-75, 38), (-80, 32), (-85, 30), (-90, 29), (-97, 26), (-105, 22), (-110, 24), (-115, 30), (-125, 40), (-125, 49), (-140, 60), (-155, 58), (-165, 60)],
    [(-80, 10), (-75, 5), (-70, 0), (-60, -5), (-50, -5), (-40, -10), (-35, -15), (-40, -25), (-50, -30), (-60, -35), (-65, -45), (-70, -55), (-75, -50), (-75, -35), (-80, -20), (-80, -5)],
    [(-10, 36), (-5, 40), (0, 44), (5, 44), (10, 45), (15, 45), (20, 42), (25, 40), (30, 38), (35, 36), (30, 42), (25, 45), (20, 50), (15, 55), (10, 58), (5, 60), (0, 58), (-5, 55), (-10, 50), (-10, 43)],
    [(-17, 15), (-10, 20), (-5, 25), (0, 30), (10, 35), (20, 32), (30, 31), (35, 28), (40, 20), (45, 12), (50, 10), (45, 0), (40, -10), (35, -20), (30, -30), (20, -35), (15, -30), (12, -18), (10, -5), (5, 5), (0, 5), (-5, 5), (-10, 5), (-15, 10)],
    [(35, 36), (40, 42), (45, 45), (50, 50), (60, 55), (70, 60), (80, 65), (90, 70), (100, 72), (110, 70), (120, 72), (130, 70), (140, 72), (150, 70), (160, 65), (160, 60), (150, 55), (140, 45), (135, 40), (130, 35), (125, 30), (120, 25), (115, 20), (110, 10), (105, 5), (100, 10), (95, 15), (90, 20), (85, 20), (80, 15), (75, 10), (72, 20), (65, 25), (60, 28), (55, 28), (50, 30), (45, 30), (40, 32), (35, 36)],
    [(113, -22), (114, -30), (120, -34), (130, -32), (140, -38), (145, -38), (150, -37), (153, -27), (150, -22), (145, -15), (140, -12), (135, -12), (130, -12), (125, -15), (120, -20), (115, -22)],
]


def lonlat_to_xy(lon, lat, x0, y0, w, h):
    return (x0 + (lon + 180.0) / 360.0 * w, y0 + (75.0 - lat) / 135.0 * h)


def draw_map(d, x, y, w, h, pins):
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    for poly in CONTINENTS:
        pts = [lonlat_to_xy(lon, lat, x, y, w, h) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LANDLINE)
    for p in pins:
        px, py = lonlat_to_xy(p["lon"], p["lat"], x, y, w, h)
        num_disc(d, px, py, 8, p["n"], fill=TEAL)


def main():
    with open(os.path.join(BASE, "stories.json"), encoding="utf-8") as fh:
        S = json.load(fh)

    n_stories = 1 + len(S["cards"]) + len(S["also"])
    regions = sorted({c["region"] for c in S["cards"]} | {a["region"] for a in S["also"]} | {S["lead"]["region"]})
    fields = sorted({c["field"] for c in S["cards"]} | {a["field"] for a in S["also"]} | {S["lead"]["field"]})
    counts = f"{n_stories} DATED STORIES · {len(regions)} REGIONS · {len(fields)} FIELDS · EVERY ONE FROM SUNDAY 6 DECEMBER 2026, UTC"

    img = Image.new("RGB", (PW, PH), PAPER)
    d = ImageDraw.Draw(img)
    M = 10  # outer margin
    W = PW - 2 * M

    # --- top bar ------------------------------------------------------------
    d.rectangle([M, M, M + W, M + 24], fill=TEAL)
    d.text((M + 10, M + 5), "THE WORLD ON ONE PAGE", font=fnt("sansb", 12), fill=(255, 255, 255))
    cw = d.textlength(counts, font=fnt("sansb", 10))
    d.text((M + W - 10 - cw, M + 6), counts, font=fnt("sansb", 10), fill=(255, 226, 180))

    # --- masthead -----------------------------------------------------------
    y = M + 34
    d.text((M + 4, y), S["title"], font=fnt("serifb", 46), fill=TEAL)
    dn = S["daynote"]
    dnw = d.textlength(dn, font=fnt("sansb", 11))
    d.text((M + W - 4 - dnw, y + 16), dn, font=fnt("sansb", 11), fill=MUTE)
    y += 56
    d.rectangle([M + 4, y, M + W - 4, y + 3], fill=ORANGE)
    y += 10
    d.text((M + 4, y), S["date"], font=fnt("serifb", 32), fill=INK)
    y += 42
    sub = fit(d, S["subhead"], fnt("sansb", 15), W - 8, max_lines=1)
    d.text((M + 4, y), sub[0], font=fnt("sansb", 15), fill=RED)
    y += 26

    # --- UTC strip ----------------------------------------------------------
    d.rectangle([M, y, M + W, y + 26], fill=TEALD)
    d.text((M + 10, y + 7), "SUNDAY IN UTC", font=fnt("sansb", 10), fill=(255, 226, 180))
    ux = M + 112
    for t, label in S["utc"]:
        d.text((ux, y + 7), t, font=fnt("sansb", 10), fill=(255, 200, 120))
        tw = d.textlength(t, font=fnt("sansb", 10))
        d.text((ux + tw + 4, y + 7), label, font=fnt("sans", 10), fill=(255, 255, 255))
        ux += tw + 8 + d.textlength(label, font=fnt("sans", 10)) + 12
    y += 32

    # --- lead feature -------------------------------------------------------
    lead = S["lead"]
    ly, lh = y, 148
    d.rectangle([M, ly, M + W, ly + lh], fill=PANEL, outline=RULE, width=1)
    d.rectangle([M, ly, M + 6, ly + lh], fill=TEAL)
    lx = M + 18
    num_disc(d, lx + 10, ly + 18, 12, 1)
    tag_pill(d, M + W - 310, ly + 8, lead["tag"])
    d.text((lx + 28, ly + 8), lead["kicker"], font=fnt("sansb", 11), fill=TEAL)
    hl = fit(d, lead["headline"], fnt("serifb", 25), W - 330, max_lines=2)
    ty = ly + 28
    for line in hl:
        d.text((lx, ty), line, font=fnt("serifb", 25), fill=INK)
        ty += 29
    body = wrap(d, lead["body"], fnt("sans", 12), W - 330)
    for line in body[:3]:
        d.text((lx, ty), line, font=fnt("sans", 12), fill=INK)
        ty += 15
    ty += 2
    d.text((lx, ty), "WHY IT MATTERS  ", font=fnt("sansb", 11), fill=RED)
    ww = d.textlength("WHY IT MATTERS  ", font=fnt("sansb", 11))
    why = fit(d, lead["why"], fnt("sans", 11), W - 330 - ww, max_lines=1)
    d.text((lx + ww, ty), why[0], font=fnt("sans", 11), fill=INK)
    ty += 17
    d.text((lx, ty), lead["source"], font=fnt("sans", 10), fill=MUTE)
    # toll chart on the right
    cx0 = M + W - 292
    d.line([cx0, ly + 14, cx0, ly + lh - 12], fill=FAINT, width=1)
    d.text((cx0 + 12, ly + 10), "THE TOLL", font=fnt("sansb", 11), fill=TEAL)
    maxv = max(c["value"] for c in lead["chart"])
    cy = ly + 32
    for c in lead["chart"]:
        d.text((cx0 + 12, cy), c["label"], font=fnt("sansb", 11), fill=INK)
        bw = max(4, int(190 * c["value"] / maxv))
        d.rectangle([cx0 + 12, cy + 15, cx0 + 12 + bw, cy + 27], fill=ORANGE if c["value"] == 8 else TEAL)
        d.text((cx0 + 12 + bw + 6, cy + 14), str(c["value"]), font=fnt("sansb", 12), fill=INK)
        d.text((cx0 + 12, cy + 29), c["note"], font=fnt("sans", 9), fill=MUTE)
        cy += 38
    y = ly + lh + 8

    # --- main zone: cards left, map rail right ------------------------------
    mz_y, mz_h = y, 378
    cards_x, cards_w = M, 648
    rail_x, rail_w = M + 654, W - 654
    card_w, card_h, gap = 321, 58, 6
    for i, c in enumerate(S["cards"]):
        row, col = divmod(i, 2)
        cx = cards_x + col * (card_w + gap)
        cy = mz_y + row * (card_h + gap)
        d.rectangle([cx, cy, cx + card_w, cy + card_h], fill=PANEL, outline=RULE, width=1)
        scene(d, cx + 1, cy + 1, 52, card_h - 2, c["scene"])
        num_disc(d, cx + 12, cy + 12, 9, c["n"])
        tag_pill(d, cx + card_w - 4, cy + 4, c["tag"])
        tx = cx + 60
        d.text((tx, cy + 4), c["kicker"], font=fnt("sansb", 8), fill=TEAL)
        hl = fit(d, c["headline"], fnt("sansb", 11), card_w - 60 - 70, max_lines=2)
        hy = cy + 15
        for line in hl:
            d.text((tx, hy), line, font=fnt("sansb", 11), fill=INK)
            hy += 13
        sm = fit(d, c["summary"], fnt("sans", 9), card_w - 60 - 6, max_lines=1)
        d.text((tx, cy + 42), sm[0], font=fnt("sans", 9), fill=(74, 68, 56))
        d.text((tx, cy + 51), c["source"], font=fnt("sans", 8), fill=MUTE)
    # rail: map
    d.rectangle([rail_x, mz_y, rail_x + rail_w, mz_y + 268], fill=PANEL, outline=RULE, width=1)
    d.text((rail_x + 10, mz_y + 8), S["map_title"], font=fnt("sansb", 13), fill=TEAL)
    d.text((rail_x + rail_w - 118, mz_y + 10), S["map_note"], font=fnt("sans", 9), fill=MUTE)
    draw_map(d, rail_x + 8, mz_y + 30, rail_w - 16, 138, S["map_pins"])
    # map legend, two columns
    leg = [p["label"] for p in S["map_pins"]]
    ly2 = mz_y + 174
    for i, lab in enumerate(leg):
        col, row = divmod(i, 7)
        lx2 = rail_x + 10 + col * 168
        ly3 = ly2 + row * 12
        d.text((lx2, ly3), f"{i + 1}", font=fnt("sansb", 8), fill=TEAL)
        d.text((lx2 + 12, ly3), lab, font=fnt("sans", 8), fill=INK)
    # rail: stats
    sy = mz_y + 276
    d.rectangle([rail_x, sy, rail_x + rail_w, mz_y + mz_h], fill=TEALP, outline=RULE, width=1)
    d.text((rail_x + 10, sy + 6), "BY THE NUMBERS", font=fnt("sansb", 11), fill=TEAL)
    for i, (num, lab) in enumerate(S["stats"]):
        col, row = divmod(i, 2)
        sx = rail_x + 12 + col * 170
        syy = sy + 24 + row * 38
        d.text((sx, syy), num, font=fnt("sansb", 19), fill=TEAL)
        d.text((sx, syy + 22), lab, font=fnt("sans", 9), fill=MUTE)
    y = mz_y + mz_h + 8

    # --- also list ----------------------------------------------------------
    d.text((M + 4, y), "ALSO ON SUNDAY 6 DECEMBER", font=fnt("sansb", 13), fill=TEAL)
    note = f"{len(S['also'])} more dated stories, each with its source"
    nw = d.textlength(note, font=fnt("sans", 10))
    d.text((M + W - 4 - nw, y + 2), note, font=fnt("sans", 10), fill=MUTE)
    y += 18
    d.rectangle([M + 4, y, M + W - 4, y + 2], fill=ORANGE)
    y += 6
    col_w = (W - 16) // 3
    rows = math.ceil(len(S["also"]) / 3)
    for i, a in enumerate(S["also"]):
        col, row = divmod(i, rows)
        ax = M + 4 + col * (col_w + 8)
        ay = y + row * 13
        d.text((ax, ay), str(a["n"]), font=fnt("sansb", 9), fill=ORANGE)
        txt = f"{a['text']}  ({a['source']})"
        lines = fit(d, txt, fnt("sans", 9), col_w - 18, max_lines=1)
        d.text((ax + 16, ay), lines[0], font=fnt("sans", 9), fill=INK)
    y += rows * 13 + 6

    # --- date check ---------------------------------------------------------
    d.rectangle([M, y, M + W, y + 38], fill=ORANGEP, outline=RED, width=1)
    d.rectangle([M + 10, y + 11, M + 10 + d.textlength("DATE CHECK", font=fnt("sansb", 11)) + 12, y + 27], fill=RED)
    d.text((M + 16, y + 12), "DATE CHECK", font=fnt("sansb", 11), fill=(255, 255, 255))
    dc = fit(d, S["datecheck"], fnt("sans", 10), W - 130, max_lines=2)
    dy = y + 4
    for line in dc:
        d.text((M + 118, dy), line, font=fnt("sans", 10), fill=INK)
        dy += 14
    y += 44

    # --- legend -------------------------------------------------------------
    lx = M + 4
    for tag, expl in [("OFFICIAL", "an authority's own word or count"),
                      ("CONFIRMED", "two or more outlets"),
                      ("REPORTED", "one outlet or monitor"),
                      ("CLAIM", "one side's word, unverified")]:
        col = TAGCOL[tag]
        font = fnt("sansb", 9)
        tw = d.textlength(tag, font=font)
        d.rounded_rectangle([lx, y, lx + tw + 12, y + 15], radius=7, fill=col)
        d.text((lx + 6, y + 3), tag, font=font, fill=(255, 255, 255))
        lx += tw + 18
        d.text((lx, y + 3), expl, font=fnt("sans", 9), fill=MUTE)
        lx += d.textlength(expl, font=fnt("sans", 9)) + 18
    foot = "Scenes are drawings, not photos · times UTC"
    fw = d.textlength(foot, font=fnt("sans", 9))
    d.text((M + W - 4 - fw, y + 3), foot, font=fnt("sans", 9), fill=MUTE)

    out = os.path.join(BASE, "entry.png")
    img.save(out, "JPEG", quality=80, optimize=True)
    print(f"wrote {out} {os.path.getsize(out)} bytes, {n_stories} stories, "
          f"{len(regions)} regions, {len(fields)} fields")


if __name__ == "__main__":
    main()
