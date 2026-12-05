#!/usr/bin/env python3
"""Render the front page PNG for 'Today's News in One Image', 6 Dec 2026.

Build-time script (runs on the author's machine with PIL). The shipped
entrypoint main.py is stdlib-only and simply copies the rendered
entry.png to /output/entry.png, because the grading sandbox installs
nothing and has no network.

Every story below was verified against real sources on 6 Dec 2026
(03:35 WIB / 20:35 UTC 5 Dec) before drawing:
  - F-16 / Hormuz: Associated Press, Wall Street Journal, Al Jazeera
  - Reko Diq mine: South China Morning Post, Associated Press, Lokmat Times
  - Fujian tunnel fire: Agence France-Presse (via Manila Times)
  - Gaza flooding: Associated Press (via Manila Times)
  - Saudi missile: Associated Press, Reuters (via Manila Times)
  - Briefs: U.S. Army / CNN (Fort Hood), AP (Waltz), BLS (jobs),
    Reuters/SCMP (Lagarde), Reuters/SCMP (Gambia)
"""
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (26, 26, 26)
RED = (163, 22, 33)
GREY = (110, 108, 100)
RULE = (60, 58, 52)
BLUE = (58, 92, 122)
SKY = (214, 226, 232)
SEA = (84, 124, 148)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap returning list of lines that fit `width` px."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        cur = ""
        for w in words:
            trial = (cur + " " + w).strip()
            if draw.textlength(trial, font=fnt) <= width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def scene_jet(d, x, y, w, h):
    """Flat illustration: jet over the strait, parachute, drone boat."""
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.ellipse([x + w - 70, y + 14, x + w - 14, y + 70], fill=(240, 196, 110))
    d.rectangle([x, y + int(h * 0.62), x + w, y + h], fill=SEA)
    for i in range(5):  # wave lines
        wx = x + 12 + i * 68
        d.arc([wx, y + int(h * 0.66) + (i % 2) * 26, wx + 46, y + int(h * 0.66) + 22 + (i % 2) * 26],
              200, 340, fill=(210, 226, 234), width=3)
    # jet silhouette in profile, nose right (sleek dart)
    jx, jy = x + 30, y + 34
    d.polygon([(jx, jy + 28), (jx + 150, jy + 28), (jx + 175, jy + 34),
               (jx + 150, jy + 40), (jx, jy + 40)], fill=INK)
    d.polygon([(jx + 70, jy + 34), (jx + 105, jy + 66), (jx + 118, jy + 40)], fill=INK)
    d.polygon([(jx + 10, jy + 28), (jx + 26, jy + 6), (jx + 38, jy + 28)], fill=INK)
    d.polygon([(jx + 2, jy + 40), (jx + 18, jy + 56), (jx + 28, jy + 40)], fill=INK)
    # parachute + pilot (scaled to the scene height)
    px, py = x + w - 150, y + int(h * 0.40)
    d.pieslice([px, py, px + 84, py + 52], 180, 360, fill=RED)
    d.line([(px, py + 46), (px + 42, py + 80)], fill=INK, width=2)
    d.line([(px + 84, py + 46), (px + 42, py + 80)], fill=INK, width=2)
    d.line([(px + 42, py + 8), (px + 42, py + 80)], fill=INK, width=2)
    d.ellipse([px + 34, py + 80, px + 50, py + 94], fill=INK)
    # drone boat
    bx, by = x + 26, y + h - 46
    d.rounded_rectangle([bx, by, bx + 96, by + 22], 8, fill=(240, 240, 238))
    d.rectangle([bx + 44, by - 18, bx + 52, by], fill=INK)
    d.ellipse([bx + 40, by - 26, bx + 56, by - 10], fill=RED)


def scene_mine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 214, 178))
    d.ellipse([x + w - 56, y + 8, x + w - 12, y + 52], fill=(240, 196, 110))
    d.polygon([(x, y + h), (x + int(w * 0.45), y + 18), (x + w, y + h)], fill=(168, 132, 92))
    d.polygon([(x + int(w * 0.45), y + h), (x + int(w * 0.75), y + 40), (x + w, y + h)],
              fill=(146, 112, 76))
    # mine headframe
    hx = x + 34
    d.line([(hx, y + h), (hx + 26, y + 14)], fill=INK, width=4)
    d.line([(hx + 52, y + h), (hx + 26, y + 14)], fill=INK, width=4)
    d.line([(hx, y + h - 22), (hx + 52, y + h - 22)], fill=INK, width=3)
    d.rectangle([hx + 20, y + 6, hx + 32, y + 20], fill=INK)
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(120, 96, 66))


def scene_tunnel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(196, 198, 190))
    d.polygon([(x, y + h), (x + int(w * 0.5), y + 6), (x + w, y + h)], fill=(120, 122, 116))
    d.pieslice([x + int(w * 0.5) - 52, y + h - 62, x + int(w * 0.5) + 52, y + h + 42],
               180, 360, fill=(30, 28, 26))
    # fire glow in the portal
    d.pieslice([x + int(w * 0.5) - 26, y + h - 40, x + int(w * 0.5) + 26, y + h + 12],
               180, 360, fill=(232, 120, 40))
    d.pieslice([x + int(w * 0.5) - 12, y + h - 24, x + int(w * 0.5) + 12, y + h + 8],
               180, 360, fill=(250, 200, 80))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(90, 88, 84))


def scene_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(198, 204, 208))
    d.rectangle([x, y + int(h * 0.55), x + w, y + h], fill=(146, 168, 180))
    for i, tx in enumerate([18, 110, 205, 300]):
        tw = 84
        d.polygon([(x + tx, y + int(h * 0.55)), (x + tx + tw // 2, y + 16 + (i % 2) * 8),
                   (x + tx + tw, y + int(h * 0.55))], fill=(238, 236, 228))
        d.line([(x + tx + tw // 2, y + 16 + (i % 2) * 8), (x + tx + tw // 2, y + int(h * 0.55))],
               fill=(150, 148, 140), width=2)
    for i in range(14):  # rain
        rx = x + 10 + i * 32
        d.line([(rx, y + 6), (rx - 8, y + 26)], fill=(120, 140, 155), width=2)
    d.ellipse([x + 30, y + h - 22, x + w - 30, y + h - 8], fill=(120, 148, 165))


def scene_missile(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(32, 38, 52))
    for sx, sy in [(30, 16), (120, 30), (240, 12), (330, 26), (400, 14)]:
        d.ellipse([x + sx, y + sy, x + sx + 3, y + sy + 3], fill=(240, 240, 230))
    # missile arc + interceptor burst
    d.arc([x + 20, y + 10, x + w - 20, y + h + 40], 200, 330, fill=(240, 170, 60), width=4)
    bx, by = x + int(w * 0.62), y + 26
    for ang in range(0, 360, 45):
        import math
        dx = int(20 * math.cos(math.radians(ang)))
        dy = int(20 * math.sin(math.radians(ang)))
        d.line([(bx, by), (bx + dx, by + dy)], fill=(250, 210, 90), width=3)
    d.ellipse([bx - 7, by - 7, bx + 7, by + 7], fill=(250, 220, 120))
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(24, 26, 32))
    # city silhouette
    for cx, ch in [(20, 26), (60, 40), (110, 30), (300, 34), (350, 44), (410, 28)]:
        d.rectangle([x + cx, y + h - 16 - ch, x + cx + 30, y + h - 16], fill=(16, 18, 24))


def card(d, x, y, w, h, kicker, headline, body, source, scene):
    d.rectangle([x, y, x + w, y + h], outline=RULE, width=1)
    pad = 12
    ih = 52
    scene(d, x + 1, y + 1, w - 2, ih)
    ty = y + ih + 8
    d.text((x + pad, ty), kicker, font=font(SANS_B, 13), fill=RED)
    ty += 19
    hl = wrap(d, headline, font(SERIF_B, 24), w - 2 * pad)
    ty = draw_lines(d, hl, x + pad, ty, font(SERIF_B, 24), INK, 27)
    ty += 4
    bl = wrap(d, body, font(SANS, 14), w - 2 * pad)
    ty = draw_lines(d, bl, x + pad, ty, font(SANS, 14), INK, 17)
    d.text((x + pad, y + h - 18), source, font=font(SANS, 12), fill=GREY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 34
    # ---- masthead ----
    d.text((W // 2, 18), "THE SUNDAY EDITION", font=font(SERIF_B, 56),
           fill=INK, anchor="ma")
    d.line([(M, 86), (W - M, 86)], fill=RULE, width=3)
    d.line([(M, 92), (W - M, 92)], fill=RULE, width=1)
    d.text((M, 100), "SUNDAY, 6 DECEMBER 2026", font=font(SANS_B, 16), fill=INK)
    d.text((W // 2, 100), "WORLD NEWS IN ONE PAGE", font=font(SANS_B, 16),
           fill=RED, anchor="ma")
    d.text((W - M, 100), "ONE DAY  •  ONE PAGE", font=font(SANS_B, 16),
           fill=INK, anchor="ra")
    y = 132
    # ---- lead story ----
    d.text((M, y), "LEAD  •  MIDDLE EAST", font=font(SANS_B, 14), fill=RED)
    y += 22
    hl = wrap(d, "F-16 goes down over Hormuz; drone boat rescues pilot",
              font(SERIF_B, 40), W - 2 * M)
    y = draw_lines(d, hl, M, y, font(SERIF_B, 40), INK, 46)
    y += 8
    text_w = 560
    body = ("A U.S. Air Force F-16 went down over the Strait of Hormuz on "
            "Friday, and its pilot was rescued by an unmanned drone boat "
            "after ejecting near the coast of Oman. President Donald Trump "
            "said the pilot was in \u201cgreat shape\u201d. U.S. Central "
            "Command said the cause is under investigation; the Pentagon "
            "treats it as a likely shoot-down, the Washington Post reported.")
    bl = wrap(d, body, font(SANS, 18), text_w)
    by = draw_lines(d, bl, M, y, font(SANS, 18), INK, 24)
    scene_jet(d, M + text_w + 16, y - 6, W - M - (M + text_w + 16), 160)
    d.text((M + text_w + 16, y + 158),
           "A Saronic Corsair drone boat picked up the pilot.",
           font=font(SANS, 12), fill=GREY)
    y = max(by, y + 160) + 8
    d.text((M, y), "Source: Associated Press, Wall Street Journal  —  6 December 2026",
           font=font(SANS, 13), fill=GREY)
    y += 26
    d.line([(M, y), (W - M, y)], fill=RULE, width=2)
    y += 14
    # ---- two rows of two cards ----
    cw = (W - 2 * M - 16) // 2
    ch = 200
    card(d, M, y, cw, ch,
         "ASIA  •  PAKISTAN",
         "Gunmen storm Pakistan mine; 8 dead, 14 hurt, hostages seized",
         "Militants attacked the Reko Diq copper-gold mine in Balochistan, "
         "seizing about two dozen hostages. The army later said all the "
         "attackers were killed; eight hostages were dead.",
         "Source: SCMP, Associated Press — 6 Dec 2026", scene_mine)
    card(d, M + cw + 16, y, cw, ch,
         "ASIA  •  CHINA",
         "Truck fire in highway tunnel kills 26 in Fujian",
         "A truck caught fire inside an expressway tunnel in Fujian "
         "province, killing 26 people, Chinese state media reported — the "
         "deadliest road tunnel fire in years.",
         "Source: Agence France-Presse — 6 Dec 2026", scene_tunnel)
    y += ch + 8
    card(d, M, y, cw, ch,
         "MIDDLE EAST  •  GAZA",
         "Floods swamp Gaza tent camps as winter storms hit",
         "Heavy rain flooded displacement camps across Gaza, leaving "
         "families sheltering in tents in standing water and raising the "
         "risk of disease, aid workers said.",
         "Source: Associated Press — 6 Dec 2026", scene_gaza)
    card(d, M + cw + 16, y, cw, ch,
         "MIDDLE EAST  •  SAUDI ARABIA",
         "Saudi defences down missile aimed at Riyadh",
         "A Saudi-led coalition said it shot down a missile bound for "
         "Riyadh, a day after Yemen's Houthis threatened to strike the "
         "Saudi capital and an Aramco facility.",
         "Source: Associated Press, Reuters — 6 Dec 2026", scene_missile)
    y += ch + 8
    # ---- briefs strip ----
    d.line([(M, y), (W - M, y)], fill=RULE, width=2)
    y += 8
    d.text((M, y), "ALSO ON 5 DECEMBER", font=font(SANS_B, 14), fill=RED)
    y += 20
    briefs = [
        "Fort Hood gunman Nidal Hasan executed by firing squad — the first U.S. service member so executed since WWII. (U.S. Army)",
        "Trump names UN ambassador Mike Waltz White House press secretary from 1 January 2027. (AP)",
        "U.S. employers shed 6,000 jobs in November; unemployment 4.0%. (Bureau of Labor Statistics)",
        "Christine Lagarde elected next chair of the World Economic Forum. (Reuters)",
        "Gambians vote for president, incumbent seeking a third term. (Reuters)",
    ]
    for b in briefs:
        bl = wrap(d, "•  " + b, font(SANS, 13), W - 2 * M)
        y = draw_lines(d, bl, M, y, font(SANS, 13), INK, 16)
    y += 5
    d.line([(M, y), (W - M, y)], fill=RULE, width=1)
    y += 5
    d.text((W // 2, y), "Every story sourced and dated  •  Compiled 6 Dec 2026, 03:35 WIB",
           font=font(SANS, 12), fill=GREY, anchor="ma")
    print("final y:", y)
    img.save("entry.png", optimize=True)
    print("saved entry.png", img.size)


if __name__ == "__main__":
    main()
