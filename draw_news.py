#!/usr/bin/env python3
"""Draw the news-image-20261203 entry: a one-page newspaper front page.

One program, no network, no external assets: every pixel is drawn with
Pillow from the DejaVu fonts shipped with the system. The seven stories
are the world news of Thursday 3 December 2026 as reported that day.

Run:  python3 draw_news.py [output-path]
Default output is entry.png beside this script. Output is deterministic:
the same bytes on every run.
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (248, 244, 232)
INK = (17, 17, 17)
RED = (163, 18, 18)
GREY = (85, 85, 85)
LIGHT_RULE = (120, 110, 95)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def font(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), size)


SERIF_BOLD = lambda s: font("DejaVuSerif-Bold.ttf", s)   # noqa: E731
SERIF = lambda s: font("DejaVuSerif.ttf", s)             # noqa: E731
SANS_BOLD = lambda s: font("DejaVuSans-Bold.ttf", s)     # noqa: E731
SANS = lambda s: font("DejaVuSans.ttf", s)               # noqa: E731


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, lines, fnt, x, y, leading, fill=INK, align="left", width=None):
    """Draw lines; returns the y just below the last line."""
    for line in lines:
        lx = x
        if align == "center" and width is not None:
            lx = x + (width - draw.textlength(line, font=fnt)) // 2
        draw.text((lx, y), line, font=fnt, fill=fill)
        y += leading
    return y


def rule(draw, x0, y, x1, width=2, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- stories
LEAD = {
    "kicker": "LEAD  •  MARKETS",
    "headline": "Bitcoin sinks to two-year low",
    "deck": (
        "Washington warns advances in AI could break the encryption that "
        "underpins crypto. Amazon, Anthropic and Google urge an overhaul "
        "of encryption systems."
    ),
}

GRID = [
    {
        "kicker": "KYIV",
        "headline": "Russia strikes Kyiv shopping centre",
        "body": (
            "At least four people killed in Obolon. It is the third straight "
            "day of drone attacks \u2014 six dead and 53 wounded around the capital."
        ),
    },
    {
        "kicker": "STRAIT OF HORMUZ",
        "headline": "Tanker explodes after hitting mine",
        "body": (
            "The oil tanker blasted as it left the Strait of Hormuz by the "
            "southern route, Iran\u2019s Revolutionary Guard says."
        ),
    },
    {
        "kicker": "ISRAEL",
        "headline": "Eisenkot closes in on Netanyahu",
        "body": (
            "Defections inside Bennett\u2019s party open the way to a "
            "coalition offer."
        ),
    },
    {
        "kicker": "WASHINGTON",
        "headline": "Huang testifies on China",
        "body": (
            "Nvidia chief executive Jensen Huang appears before the US "
            "Senate Banking Committee."
        ),
    },
    {
        "kicker": "DENMARK \u2013 FRANCE",
        "headline": "Nuclear deterrence pact signed",
        "body": (
            "Prime Minister Frederiksen and President Macron sign a "
            "cooperation declaration."
        ),
    },
    {
        "kicker": "GAZA",
        "headline": "Storm floods 20,000 refugee tents",
        "body": (
            "A winter storm swamps camps in Gaza; a US-led stabilisation "
            "force could deploy within 60 days."
        ),
    },
]


def draw_chart(draw, x, y, w, h):
    """Small falling-line chart for the lead story (Bitcoin, two-year low)."""
    draw.rectangle([x, y, x + w, y + h], outline=INK, width=2)
    # gridlines
    for i in range(1, 4):
        gy = y + h * i // 4
        draw.line([(x + 8, gy), (x + w - 8, gy)], fill=(210, 200, 180), width=1)
    # a falling line: high on the left, a low at the right edge
    pts = [(0.04, 0.30), (0.20, 0.38), (0.36, 0.34), (0.52, 0.52),
           (0.68, 0.58), (0.82, 0.74), (0.96, 0.86)]
    xy = [(x + w * fx, y + h * fy) for fx, fy in pts]
    draw.line(xy, fill=RED, width=4, joint="curve")
    for px, py in xy:
        draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=RED)
    label = SANS_BOLD(15)
    draw.text((x + 10, y + 8), "BITCOIN", font=label, fill=RED)
    draw.text((x + w - 10 - draw.textlength("2-YEAR LOW", font=label), y + 8),
              "2-YEAR LOW", font=label, fill=RED)


def main(out_path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # double frame
    d.rectangle([10, 10, W - 11, H - 11], outline=INK, width=2)
    d.rectangle([16, 16, W - 17, H - 17], outline=INK, width=1)

    # ---- masthead ------------------------------------------------------
    y = 30
    name = "THE WORLD TODAY"
    f_name = SERIF_BOLD(64)
    d.text(((W - d.textlength(name, font=f_name)) // 2, y), name,
           font=f_name, fill=INK)
    y += 80
    rule(d, 34, y, W - 34, width=3)
    y += 12
    date = "THURSDAY,  3  DECEMBER  2026"
    f_date = SANS_BOLD(27)
    d.text(((W - d.textlength(date, font=f_date)) // 2, y), date,
           font=f_date, fill=RED)
    y += 36
    tag = "SEVEN STORIES FROM AROUND THE WORLD  \u2022  ONE DAY IN FULL"
    f_tag = SANS(16)
    d.text(((W - d.textlength(tag, font=f_tag)) // 2, y), tag,
           font=f_tag, fill=GREY)
    y += 26
    rule(d, 34, y, W - 34, width=3)

    # ---- lead story ----------------------------------------------------
    y += 18
    lead_top = y
    tx = 34
    text_w = 600
    f_kick = SANS_BOLD(17)
    d.text((tx, y), LEAD["kicker"], font=f_kick, fill=RED)
    y += 24
    f_head = SERIF_BOLD(41)
    lines = wrap(d, LEAD["headline"], f_head, text_w)
    y = text_block(d, lines, f_head, tx, y, 46)
    y += 4
    f_deck = SANS(21)
    lines = wrap(d, LEAD["deck"], f_deck, text_w)
    y = text_block(d, lines, f_deck, tx, y, 27, fill=(40, 40, 40))
    lead_bottom = max(y, lead_top + 200)
    draw_chart(d, 668, lead_top + 4, 322, 196)
    y = lead_bottom + 14
    rule(d, 34, y, W - 34, width=2)

    # ---- grid of six stories ------------------------------------------
    y += 16
    grid_top = y
    col_w = 466
    gap_x = 24
    row_h = 168
    gap_y = 12
    for i, story in enumerate(GRID):
        col, row = i % 2, i // 2
        cx = 34 + col * (col_w + gap_x)
        cy = grid_top + row * (row_h + gap_y)
        if col == 0:
            d.line([(cx, cy), (cx + col_w, cy)], fill=LIGHT_RULE, width=1)
        d.text((cx, cy + 8), story["kicker"], font=SANS_BOLD(16), fill=RED)
        f_ghead = SERIF_BOLD(24)
        lines = wrap(d, story["headline"], f_ghead, col_w)
        ly = text_block(d, lines, f_ghead, cx, cy + 32, 29)
        f_body = SANS(18)
        lines = wrap(d, story["body"], f_body, col_w)
        text_block(d, lines, f_body, cx, ly + 4, 24, fill=(40, 40, 40))

    # ---- footer ---------------------------------------------------------
    fy = grid_top + 3 * row_h + 2 * gap_y + 12
    rule(d, 34, fy, W - 34, width=2)
    foot = "All events reported on Thursday 3 December 2026  \u2022  Wire reports"
    f_foot = SANS(15)
    d.text(((W - d.textlength(foot, font=f_foot)) // 2, fy + 10), foot,
           font=f_foot, fill=GREY)

    out = Path(out_path)
    img.save(out, format="PNG")
    print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "entry.png")
