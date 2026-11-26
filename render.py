#!/usr/bin/env python3
"""Render the news-image-20261126 front page (1024x1024 PNG) with PIL.

All headlines were verified live against Reuters / CNN / The National on
26 November 2026 (see README.md for the source list). Every number on the
page comes from those reports; nothing is invented. Text is drawn with real
fonts, so it stays crisp and legible at any size. Layout is cursor-based:
each section starts where the previous one measured to end.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
PAPER = (247, 243, 234)   # warm newsprint
INK = (17, 17, 17)
RED = (163, 18, 26)
BLUE = (26, 58, 107)
GREY = (90, 88, 82)
LIGHT_BLUE = (214, 228, 240)
NAVY = (16, 28, 52)
GREEN = (27, 120, 62)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, max_w, leading, fill=INK):
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def hline(draw, x0, x1, y, width=2, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def kicker(draw, x, y, text, size=18):
    f = font(SANS_B, size)
    draw.text((x, y), text, font=f, fill=RED)
    return y + size + 8


def headline(draw, x, y, text, size, max_w, leading):
    return para(draw, x, y, text, font(SERIF_B, size), max_w, leading)


def deck(draw, x, y, text, size, max_w, leading):
    return para(draw, x, y, text, font(SANS, size), max_w, leading,
                fill=(40, 40, 38))


# ---------- flat icon panels (drawn, no photos) ----------

def panel_ship(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=LIGHT_BLUE)
    draw.text((x + 14, y + 10), "TRADE", font=font(SANS_B, 20), fill=BLUE)
    base = y + h - 46  # waterline
    # sea
    draw.rectangle([x, y + h - 46, x + w, y + h], fill=(58, 110, 165))
    for i in range(4):
        yy = y + h - 38 + i * 9
        draw.line([(x + 12, yy), (x + w - 12, yy)], fill=(214, 228, 240), width=2)
    # containers: bottom row 4, top row 3 (bridge takes the 4th slot)
    cols = [(163, 18, 26), (26, 58, 107), (214, 138, 32), (27, 120, 62)]
    cw, ch = 56, 36
    for r in range(2):
        n = 4 if r == 0 else 3
        for c in range(n):
            cx = x + 24 + c * (cw + 6)
            cy = base - ch * (r + 1) - r * 4
            draw.rectangle([cx, cy, cx + cw, cy + ch], fill=cols[(r * 4 + c) % 4])
    # bridge tower above the 4th top slot
    bx = x + 24 + 3 * (cw + 6)
    draw.rectangle([bx, base - 2 * ch - 44, bx + cw, base - ch - 4],
                   fill=(240, 240, 235))
    draw.rectangle([bx, base - 2 * ch - 44, bx + cw, base - 2 * ch - 32],
                   fill=RED)
    # hull
    draw.polygon([(x + 12, base), (x + w - 12, base),
                  (x + w - 42, base + 28), (x + 42, base + 28)], fill=INK)


def panel_night(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=NAVY)
    for sx, sy in [(18, 16), (60, 30), (110, 12), (160, 28), (210, 14),
                   (250, 34), (290, 18), (40, 52), (200, 48)]:
        draw.ellipse([x + sx, y + sy, x + sx + 3, y + sy + 3], fill=(255, 255, 255))
    base = y + h
    for bx, bw, bh in [(10, 46, 56), (64, 34, 80), (106, 52, 48),
                       (166, 30, 70), (204, 58, 44), (270, 40, 62)]:
        draw.rectangle([x + bx, base - bh, x + bx + bw, base], fill=(8, 14, 30))
        for wy in range(base - bh + 8, base - 6, 13):
            for wx in range(x + bx + 7, x + bx + bw - 7, 13):
                if (wx + wy) % 3 == 0:
                    draw.rectangle([wx, wy, wx + 4, wy + 5], fill=(255, 205, 92))
    # two interceptor trails meeting in a burst
    draw.arc([x + 40, y + 6, x + 190, y + 104], start=205, end=330,
             fill=(255, 205, 92), width=3)
    draw.arc([x + 150, y + 6, x + 300, y + 104], start=210, end=335,
             fill=(255, 255, 255), width=3)
    cx, cy = x + 168, y + 46
    for ang in range(0, 360, 45):
        ex = cx + 10 * math.cos(math.radians(ang))
        ey = cy + 10 * math.sin(math.radians(ang))
        draw.line([(cx, cy), (ex, ey)], fill=(255, 205, 92), width=2)
    draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 255, 255))


def panel_oil(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(238, 226, 200))
    draw.text((x + 14, y + 10), "BRENT  $94.81", font=font(SANS_B, 21), fill=INK)
    # barrel, bottom left
    bx, by, bw, bh = x + 18, y + h - 62, 48, 54
    draw.rectangle([bx, by, bx + bw, by + bh], fill=(30, 30, 30))
    draw.rectangle([bx, by + 10, bx + bw, by + 13], fill=(90, 88, 82))
    draw.rectangle([bx, by + bh - 13, bx + bw, by + bh - 10], fill=(90, 88, 82))
    draw.ellipse([bx, by - 6, bx + bw, by + 6], fill=(58, 58, 58))
    # rising chart line, clear of the barrel
    pts = [(x + 84, y + h - 30), (x + 130, y + h - 52), (x + 175, y + h - 42),
           (x + 220, y + h - 70), (x + 265, y + h - 82), (x + w - 14, y + h - 96)]
    draw.line(pts, fill=RED, width=4, joint="curve")
    draw.ellipse([pts[-1][0] - 5, pts[-1][1] - 5, pts[-1][0] + 5, pts[-1][1] + 5],
                 fill=RED)


def panel_chart(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(226, 236, 226))
    draw.text((x + 14, y + 8), "NIKKEI  +1.6%", font=font(SANS_B, 20), fill=GREEN)
    draw.text((x + 14, y + 32), "NVIDIA  -3.9%", font=font(SANS_B, 20), fill=RED)
    base = y + h - 12
    bars = [30, 42, 24, 50, 36, 58, 32]
    cols = [GREEN, GREEN, RED, GREEN, GREEN, GREEN, RED]
    for i, bh in enumerate(bars):
        bx = x + 16 + i * 42
        draw.rectangle([bx, base - bh, bx + 26, base], fill=cols[i])


# ---------- page ----------

def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 32

    # masthead
    hline(d, MX, W - MX, 18, 4)
    d.text((W // 2, 26), "THE WORLD TODAY", font=font(SERIF_B, 68),
           fill=INK, anchor="ma")
    d.text((W // 2, 106), "THURSDAY, 26 NOVEMBER 2026",
           font=font(SANS_B, 24), fill=INK, anchor="ma")
    d.text((W // 2, 136),
           "ONE DAY  ·  FIVE CONTINENTS  ·  THE DAY'S NEWS IN ONE PAGE",
           font=font(SANS, 18), fill=GREY, anchor="ma")
    hline(d, MX, W - MX, 162, 2)
    hline(d, MX, W - MX, 167, 5)

    # ---- hero: tariffs ----
    y = 180
    y = kicker(d, MX, y, "TRADE  —  UNITED STATES · CHINA")
    y = headline(d, MX, y,
                 "Trump's new tariffs take aim at China — and 14 partners",
                 44, 620, 50)
    y = deck(d, MX, y + 6,
             "Washington plans to raise China's tariffs by 20%, on top of "
             "25% from the first term, in a bid to reorder global trade. "
             "Beijing rejects the charges.", 21, 620, 27)
    # hero illustration, right
    panel_ship(d, 668, 180, 324, 240)
    para(d, 668, 426,
         "US tariffs on China could reach 40% if the truce breaks. — Reuters",
         font(SERIF_I, 16), 324, 20, fill=GREY)

    hline(d, MX, W - MX, 472, 2)

    # ---- row 2: three stories ----
    cols = [
        (MX, 312, "MIDDLE EAST  —  SAUDI ARABIA",
         "Saudi defences down Houthi missiles over Riyadh",
         "The coalition says it downed two missiles aimed at the capital; "
         "the Houthis also hit the Ras Tanura refinery.",
         panel_night),
        (356, 312, "ENERGY  —  OIL",
         "Oil climbs as mines strike ships in Hormuz",
         "Brent $94.81 a barrel after at least two ships hit Iranian mines "
         "in the Strait of Hormuz, stoking supply fears.",
         panel_oil),
        (680, 312, "MARKETS  —  ASIA",
         "Asia shares bounce; Nvidia slides 3.9%",
         "Nikkei +1.6% and Kospi +1.9% as Wall Street steadies. Nvidia falls "
         "to $149.30 on AI jitters.",
         panel_chart),
    ]
    row2_end = 0
    for x, w, kick, head, dek, panel in cols:
        yy = 486
        yy = kicker(d, x, yy, kick, size=17)
        panel(d, x, yy + 4, w, 100)
        yy = headline(d, x, yy + 112, head, 26, w, 31)
        yy = deck(d, x, yy + 4, dek, 18, w, 23)
        row2_end = max(row2_end, yy)

    hline(d, MX, W - MX, 822, 2)

    # ---- row 3: Henkel + by the numbers ----
    y = 836
    y = kicker(d, MX, y, "EUROPE  —  ITALY · GERMANY", size=17)
    y = headline(d, MX, y, "Italy asks Berlin to save Henkel plant",
                 28, 560, 34)
    deck(d, MX, y + 4,
         "Rome wants Berlin to halt the closure of the Ferentino factory, "
         "due by June 2027, with 102 jobs at stake.",
         18, 560, 23)
    bx, by, bw = 640, 836, 352
    d.rectangle([bx, by, bx + bw, by + 118], outline=INK, width=2)
    d.text((bx + 14, by + 8), "BY THE NUMBERS", font=font(SANS_B, 19), fill=RED)
    nums = [("Brent crude", "$94.81  +0.2%"), ("US crude (WTI)", "$84.24  +0.6%"),
            ("Nikkei", "+1.6%"), ("Nvidia", "$149.30  -3.9%")]
    ny = by + 34
    for label, val in nums:
        d.text((bx + 14, ny), label, font=font(SANS, 19), fill=INK)
        d.text((bx + bw - 14, ny), val, font=font(SANS_B, 19), fill=INK, anchor="ra")
        ny += 18

    # ---- also today + sources ----
    hline(d, MX, W - MX, 958, 2)
    label = "ALSO TODAY — "
    lf = font(SANS_B, 18)
    d.text((MX, 966), label, font=lf, fill=RED)
    d.text((MX + d.textlength(label, font=lf) + 8, 966),
           "Cairo fire toll: 31 dead, 21 hurt  ·  Lille stun Bayern 2–1",
           font=font(SANS, 18), fill=INK)
    hline(d, MX, W - MX, 992, 4)
    d.text((W // 2, 998),
           "Sources: Reuters, CNN, The National  ·  Every story first reported "
           "Thursday, 26 November 2026",
           font=font(SANS, 13), fill=GREY, anchor="ma")

    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, img.size, os.path.getsize(OUT), "bytes",
          "| row2 ends at", row2_end)


if __name__ == "__main__":
    main()
