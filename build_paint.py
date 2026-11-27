#!/usr/bin/env python3
"""Paint THE WORLD TODAY - Thursday 26 November 2026.

Deterministic broadsheet digest of 36 verified news stories from 26 Nov 2026.
Writes entry.png (1024x1024, RGB) next to this script. No network, no clock,
no randomness: same input always yields byte-identical output.
Run:  python3 build_paint.py
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W = 1024
H = 1024
HERE = os.path.dirname(os.path.abspath(__file__))

PAPER = (246, 239, 221)
CARD = (255, 253, 246)
INK = (26, 35, 50)
INK_SOFT = (74, 84, 100)
RED = (163, 22, 33)
GOLD = (176, 124, 18)
TEAL = (15, 118, 110)
BLUE = (29, 78, 137)
RULE = (216, 205, 180)
TINTS = [(232, 222, 196), (222, 232, 228), (232, 224, 210), (228, 214, 205),
         (214, 226, 232), (235, 226, 210), (226, 232, 222), (232, 220, 220)]

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap_text(draw, text, fnt, max_w):
    words = text.split(" ")
    lines = []
    current = ""
    for word in words:
        trial = word if current == "" else current + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            current = trial
        else:
            if current != "":
                lines.append(current)
            current = word
    if current != "":
        lines.append(current)
    return lines


def draw_wrapped(draw, x, y, text, fnt, max_w, fill, leading):
    lines = wrap_text(draw, text, fnt, max_w)
    yy = y
    for line in lines:
        draw.text((x, yy), line, font=fnt, fill=fill)
        yy += leading
    return yy


def flame(draw, cx, cy, s, col_a, col_b):
    draw.polygon([(cx, cy - s), (cx + s * 0.55, cy - s * 0.1),
                  (cx + s * 0.3, cy + s * 0.5), (cx - s * 0.3, cy + s * 0.5),
                  (cx - s * 0.55, cy - s * 0.1)], fill=col_a)
    draw.polygon([(cx, cy - s * 0.45), (cx + s * 0.25, cy),
                  (cx + s * 0.15, cy + s * 0.35), (cx - s * 0.15, cy + s * 0.35),
                  (cx - s * 0.25, cy)], fill=col_b)


def burst(draw, cx, cy, r, col):
    for k in range(8):
        ang = k * math.pi / 4.0
        x2 = cx + int(r * 1.35 * math.cos(ang))
        y2 = cy + int(r * 1.35 * math.sin(ang))
        draw.line([(cx, cy), (x2, y2)], fill=col, width=3)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)


# Every scene draws strictly inside its (x, y, w, h) box, all positions
# fractional, so the same scene works in a 62px hero band and a 34px card band.
def scene_tariffs(draw, x, y, w, h):
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=(214, 226, 232))
    base = y + h - 4
    draw.rectangle([x + int(0.04 * w), base - int(0.40 * h),
                    x + int(0.48 * w), base], fill=RED)
    draw.rectangle([x + int(0.52 * w), base - int(0.40 * h),
                    x + int(0.96 * w), base], fill=BLUE)
    draw.rectangle([x + int(0.08 * w), base - int(0.78 * h),
                    x + int(0.44 * w), base - int(0.44 * h)], fill=GOLD)
    draw.line([(x + 4, base), (x + w - 6, base)], fill=INK, width=2)
    draw.text((x + int(0.82 * w), y + 2), "%", font=font(SANS_B, int(h * 0.55)),
              fill=INK)


def scene_drone(draw, x, y, w, h):
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=(232, 220, 220))
    cx = x + int(0.32 * w)
    cy = y + int(0.52 * h)
    draw.ellipse([cx - 10, cy - 6, cx + 10, cy + 6], fill=INK)
    for dx, dy in [(-18, -12), (18, -12), (-18, 12), (18, 12)]:
        draw.line([(cx, cy), (cx + dx, cy + dy)], fill=INK, width=2)
        draw.ellipse([cx + dx - 8, cy + dy - 2, cx + dx + 8, cy + dy + 2],
                     outline=INK, width=2)
    burst(draw, x + int(0.85 * w), y + int(0.30 * h), max(5, int(h * 0.12)),
          (217, 119, 6))


def scene_storm(draw, x, y, w, h):
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=(214, 226, 232))
    draw.ellipse([x + int(0.04 * w), y + int(0.08 * h),
                  x + int(0.30 * w), y + int(0.58 * h)], fill=(245, 176, 66))
    draw.ellipse([x + int(0.20 * w), y + int(0.04 * h),
                  x + int(0.44 * w), y + int(0.50 * h)], fill=(245, 176, 66))
    draw.ellipse([x + int(0.68 * w), y + int(0.10 * h),
                  x + int(0.88 * w), y + int(0.42 * h)], fill=(120, 130, 145))
    draw.ellipse([x + int(0.58 * w), y + int(0.22 * h),
                  x + int(0.78 * w), y + int(0.52 * h)], fill=(120, 130, 145))
    for k in range(4):
        rx0 = x + int((0.08 + k * 0.10) * w)
        draw.line([(rx0, y + h - int(0.30 * h)),
                   (rx0 - 5, y + h - int(0.08 * h))], fill=BLUE, width=2)
    draw.polygon([(x + int(0.86 * w), y + int(0.55 * h)),
                  (x + int(0.94 * w), y + int(0.55 * h)),
                  (x + int(0.88 * w), y + int(0.80 * h)),
                  (x + int(0.96 * w), y + int(0.80 * h))], fill=GOLD)


def scene_refinery(draw, x, y, w, h):
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=(232, 224, 210))
    base = y + h - 4
    for fx in [0.06, 0.20, 0.34]:
        draw.rectangle([x + int(fx * w), base - int(0.62 * h),
                        x + int((fx + 0.07) * w), base], fill=INK_SOFT)
        draw.rectangle([x + int((fx + 0.02) * w), base - int(0.74 * h),
                        x + int((fx + 0.05) * w), base - int(0.62 * h)],
                       fill=INK)
    draw.rectangle([x + int(0.48 * w), base - int(0.40 * h),
                    x + int(0.94 * w), base], fill=(120, 130, 145))
    flame(draw, x + int(0.85 * w), y + int(0.30 * h), max(5, int(h * 0.22)),
          (217, 119, 6), (245, 176, 66))


def scene_missiles(draw, x, y, w, h):
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=(222, 232, 228))
    base = y + h - 4
    for fx, fh in [(0.05, 0.34), (0.19, 0.48), (0.33, 0.28)]:
        draw.rectangle([x + int(fx * w), base - int(fh * h),
                        x + int((fx + 0.09) * w), base], fill=INK_SOFT)
    draw.arc([x + int(0.08 * w), y + int(0.05 * h),
              x + int(0.92 * w), y + int(1.10 * h)], 200, 340, fill=RED, width=3)
    draw.ellipse([x + int(0.86 * w), y + int(0.10 * h),
                  x + int(0.90 * w), y + int(0.18 * h)], fill=RED)
    draw.arc([x + int(0.16 * w), y + int(0.18 * h),
              x + int(0.84 * w), y + int(1.15 * h)], 200, 330, fill=GOLD, width=2)
    draw.ellipse([x + int(0.76 * w), y + int(0.20 * h),
                  x + int(0.79 * w), y + int(0.27 * h)], fill=GOLD)


def scene_tanker(draw, x, y, w, h):
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=(232, 220, 205))
    base = y + h - 4
    draw.rounded_rectangle([x + int(0.05 * w), base - int(0.38 * h),
                            x + int(0.86 * w), base - int(0.06 * h)],
                           radius=6, fill=(200, 90, 40))
    draw.rectangle([x + int(0.86 * w), base - int(0.32 * h),
                    x + int(0.96 * w), base - int(0.06 * h)], fill=INK)
    draw.ellipse([x + int(0.10 * w), base - int(0.10 * h),
                  x + int(0.16 * w), base + 2], fill=INK)
    draw.ellipse([x + int(0.86 * w), base - int(0.10 * h),
                  x + int(0.92 * w), base + 2], fill=INK)
    flame(draw, x + int(0.50 * w), y + int(0.30 * h), max(5, int(h * 0.20)),
          (217, 119, 6), (245, 176, 66))
    draw.ellipse([x + int(0.06 * w), y + int(0.08 * h),
                  x + int(0.14 * w), y + int(0.24 * h)], fill=(150, 150, 150))
    draw.ellipse([x + int(0.12 * w), y + int(0.04 * h),
                  x + int(0.20 * w), y + int(0.20 * h)], fill=(150, 150, 150))


def scene_city(draw, x, y, w, h):
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=(226, 232, 222))
    base = y + h - 4
    for fx, fh in [(0.04, 0.42), (0.16, 0.60), (0.28, 0.34), (0.40, 0.52)]:
        draw.rectangle([x + int(fx * w), base - int(fh * h),
                        x + int((fx + 0.09) * w), base], fill=INK_SOFT)
        draw.rectangle([x + int((fx + 0.015) * w), base - int(fh * h) + 4,
                        x + int((fx + 0.04) * w), base - int(fh * h) + 8],
                       fill=GOLD)
        draw.rectangle([x + int((fx + 0.055) * w), base - int(fh * h) + 4,
                        x + int((fx + 0.08) * w), base - int(fh * h) + 8],
                       fill=GOLD)
    draw.line([(x + int(0.60 * w), y + int(0.12 * h)),
               (x + int(0.72 * w), y + int(0.42 * h)),
               (x + int(0.84 * w), y + int(0.20 * h))],
              fill=(150, 150, 150), width=4)


def scene_euro(draw, x, y, w, h):
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=(222, 232, 228))
    cx = x + w // 2
    cy = y + h // 2
    r = int(min(w, h) * 0.34)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD,
                 outline=(140, 96, 10), width=3)
    draw.text((cx, cy - int(h * 0.28)), "E", font=font(SANS_B, int(h * 0.55)),
              fill=(140, 96, 10), anchor="ma")
    for fx in [0.06, 0.90]:
        draw.rectangle([x + int(fx * w), y + h - int(0.14 * h),
                        x + int((fx + 0.04) * w), y + h - int(0.04 * h)],
                       fill=INK_SOFT)


def scene_syringe(draw, x, y, w, h):
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=(222, 232, 228))
    draw.line([(x + int(0.08 * w), y + h - int(0.14 * h)),
               (x + int(0.82 * w), y + int(0.16 * h))], fill=TEAL, width=6)
    draw.polygon([(x + int(0.82 * w), y + int(0.16 * h)),
                  (x + int(0.94 * w), y + int(0.08 * h)),
                  (x + int(0.88 * w), y + int(0.28 * h))], fill=TEAL)
    draw.rectangle([x + int(0.10 * w), y + h - int(0.42 * h),
                    x + int(0.22 * w), y + h - int(0.14 * h)],
                   fill=(255, 255, 255), outline=TEAL, width=2)
    draw.line([(x + int(0.10 * w), y + h - int(0.28 * h)),
               (x + int(0.22 * w), y + h - int(0.28 * h))], fill=TEAL, width=2)
    draw.ellipse([x + int(0.74 * w), y + h - int(0.30 * h),
                  x + int(0.84 * w), y + h - int(0.08 * h)],
                 outline=RED, width=3)


def scene_virus(draw, x, y, w, h):
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=(232, 220, 220))
    cx = x + w // 2
    cy = y + h // 2
    rr = int(min(w, h) * 0.42)
    for k in range(10):
        ang = k * math.pi / 5.0
        ex = cx + int(rr * math.cos(ang))
        ey = cy + int(rr * math.sin(ang))
        draw.line([(cx, cy), (ex, ey)], fill=RED, width=3)
        draw.ellipse([ex - 3, ey - 3, ex + 3, ey + 3], fill=RED)
    cr = int(min(w, h) * 0.28)
    draw.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=RED)
    ir = int(min(w, h) * 0.13)
    draw.ellipse([cx - ir, cy - ir, cx + ir, cy + ir], fill=(255, 253, 246))


def scene_phone(draw, x, y, w, h):
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=(214, 226, 232))
    draw.rounded_rectangle([x + int(0.42 * w), y + int(0.06 * h),
                            x + int(0.58 * w), y + int(0.94 * h)],
                           radius=5, fill=INK)
    draw.rectangle([x + int(0.44 * w), y + int(0.14 * h),
                    x + int(0.56 * w), y + int(0.82 * h)],
                   fill=(120, 200, 220))
    draw.rectangle([x + int(0.04 * w), y + h - int(0.28 * h),
                    x + int(0.16 * w), y + h - int(0.06 * h)],
                   fill=GOLD, outline=INK, width=1)
    draw.line([(x + int(0.06 * w), y + h - int(0.17 * h)),
               (x + int(0.14 * w), y + h - int(0.17 * h))], fill=INK, width=1)
    draw.line([(x + int(0.06 * w), y + h - int(0.11 * h)),
               (x + int(0.14 * w), y + h - int(0.11 * h))], fill=INK, width=1)


def scene_rocket(draw, x, y, w, h):
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=(26, 35, 50))
    for fx, fy in [(0.08, 0.14), (0.90, 0.22), (0.16, 0.40), (0.84, 0.50),
                   (0.30, 0.10)]:
        draw.ellipse([x + int(fx * w) - 2, y + int(fy * h) - 2,
                      x + int(fx * w) + 2, y + int(fy * h) + 2],
                     fill=(255, 255, 255))
    cx = x + w // 2
    cy = y + int(0.52 * h)
    bw = int(w * 0.05)
    bh = int(h * 0.30)
    draw.polygon([(cx, cy - bh), (cx + bw, cy - int(0.10 * h)),
                  (cx + bw, cy + int(0.18 * h)), (cx - bw, cy + int(0.18 * h)),
                  (cx - bw, cy - int(0.10 * h))], fill=(255, 253, 246))
    draw.polygon([(cx, cy - bh), (cx + bw, cy - int(0.10 * h)),
                  (cx, cy - int(0.16 * h))], fill=RED)
    draw.ellipse([cx - 4, cy - int(0.08 * h), cx + 4, cy], fill=BLUE)
    draw.polygon([(cx - bw, cy + int(0.18 * h)), (cx - int(0.09 * w), cy + int(0.34 * h)),
                  (cx - bw, cy + int(0.28 * h))], fill=RED)
    draw.polygon([(cx + bw, cy + int(0.18 * h)), (cx + int(0.09 * w), cy + int(0.34 * h)),
                  (cx + bw, cy + int(0.28 * h))], fill=RED)
    flame(draw, cx, cy + int(0.36 * h), max(4, int(h * 0.12)),
          (245, 176, 66), (217, 119, 6))


def scene_satellite(draw, x, y, w, h):
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=(26, 35, 50))
    for fx, fy in [(0.06, 0.12), (0.92, 0.18), (0.12, 0.42), (0.88, 0.46),
                   (0.50, 0.08)]:
        draw.ellipse([x + int(fx * w) - 2, y + int(fy * h) - 2,
                      x + int(fx * w) + 2, y + int(fy * h) + 2],
                     fill=(255, 255, 255))
    cy = y + h // 2
    draw.rectangle([x + int(0.06 * w), cy - int(0.12 * h),
                    x + int(0.20 * w), cy + int(0.12 * h)], fill=BLUE)
    draw.rectangle([x + int(0.44 * w), cy - int(0.18 * h),
                    x + int(0.56 * w), cy + int(0.18 * h)],
                   fill=GOLD, outline=(255, 255, 255), width=1)
    draw.rectangle([x + int(0.80 * w), cy - int(0.12 * h),
                    x + int(0.94 * w), cy + int(0.12 * h)], fill=BLUE)
    draw.line([(x + w // 2, cy - int(0.18 * h)),
               (x + w // 2, cy - int(0.38 * h))], fill=(255, 255, 255), width=2)
    draw.ellipse([x + w // 2 - 3, cy - int(0.44 * h),
                  x + w // 2 + 3, cy - int(0.38 * h)], fill=RED)


def scene_chess(draw, x, y, w, h):
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=(232, 224, 210))
    cell = max(4, int(min(w, h) * 0.13))
    ox = x + w // 2 - 2 * cell
    oy = y + h // 2 - 2 * cell
    for r in range(4):
        for c in range(4):
            col = (255, 253, 246) if (r + c) % 2 == 0 else INK
            draw.rectangle([ox + c * cell, oy + r * cell,
                            ox + (c + 1) * cell, oy + (r + 1) * cell], fill=col)
    pr = max(4, int(cell * 0.45))
    draw.ellipse([ox + 3 * cell - pr, oy - 2 * pr - 2,
                  ox + 3 * cell + pr, oy - 2], fill=GOLD, outline=INK, width=2)
    draw.rectangle([ox + 3 * cell - pr + 2, oy - 2,
                    ox + 3 * cell + pr - 2, oy + 2], fill=GOLD, outline=INK)
    draw.ellipse([x + int(0.05 * w), y + h - int(0.22 * h),
                  x + int(0.05 * w) + 2 * pr, y + h - int(0.22 * h) + 2 * pr],
                 fill=INK)
    draw.ellipse([x + int(0.88 * w), y + int(0.06 * h),
                  x + int(0.88 * w) + 2 * pr, y + int(0.06 * h) + 2 * pr],
                 fill=RED)


def scene_candle(draw, x, y, w, h):
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=(232, 224, 210))
    cx = x + w // 2
    base = y + h - 4
    draw.rectangle([cx - int(0.11 * w), base - int(0.55 * h),
                    cx + int(0.11 * w), base], fill=INK_SOFT)
    draw.arc([cx - int(0.11 * w), base - int(0.72 * h),
              cx + int(0.11 * w), base - int(0.38 * h)], 180, 360, fill=INK,
             width=3)
    draw.rectangle([cx - 3, base - int(0.78 * h), cx + 3, base - int(0.55 * h)],
                   fill=(255, 253, 246))
    flame(draw, cx, y + int(0.16 * h), max(4, int(h * 0.16)),
          (217, 119, 6), (245, 176, 66))
    draw.text((x + int(0.04 * w), y + 2), "18", font=font(SANS_B, int(h * 0.34)),
              fill=RED)


SCENES = {"tariffs": scene_tariffs, "drone": scene_drone, "storm": scene_storm,
          "refinery": scene_refinery, "missiles": scene_missiles,
          "tanker": scene_tanker, "city": scene_city, "euro": scene_euro,
          "syringe": scene_syringe, "virus": scene_virus, "phone": scene_phone,
          "rocket": scene_rocket, "satellite": scene_satellite,
          "chess": scene_chess, "candle": scene_candle}

HEROES = [
    ("TARIFFS · USA", "US hits 14 economies with new tariffs",
     "Duties up to 40% on China, 15% on Japan. EU and Japan reject the case.", "tariffs"),
    ("DRONE WAR · KUWAIT", "Drone strike kills 2 Italians in Kuwait",
     "Technicians for Rheinmetall die at a military site. Kuwait blames Iran.", "drone"),
    ("THANKSGIVING · USA", "Storms ground a holiday; Macy's parade put off",
     "800,000+ lose power, 1,000+ flights axed. The 100th parade is put off.", "storm"),
]

CARDS = [
    ("SAUDI ARABIA", "Houthis hit Jazan refinery", "Nepali worker killed in fire; Riyadh intercepts missiles.", "refinery"),
    ("UKRAINE", "Russia, Ukraine trade strikes", "Trump tells Putin to pull back; 87 drones downed.", "missiles"),
    ("EGYPT", "Cairo tanker fire kills 31", "Fuel truck overturns on Ring Road; driver held.", "tanker"),
    ("GAZA", "Israeli strikes kill Hamas officials", "Nine dead as ceasefire strains; families hit.", "city"),
    ("EUROPE", "ECB picks Hernandez de Cos", "Spaniard to lead euro bank from February 2027.", "euro"),
    ("HEALTH", "HIV jab reaches Africa", "Twice-yearly lenacapavir, near 100% effective.", "syringe"),
    ("AFRICA", "Ebola cases pass 12,000", "DR Congo toll nears 5,900 in 2nd-biggest outbreak.", "virus"),
    ("TECH", "Huawei guilty of trade-secret theft", "Brooklyn jury convicts on 10 of 12 counts.", "phone"),
    ("SPACE", "First Pakistani in orbit", "Zeeshan Ali reaches China's Tiangong station.", "rocket"),
    ("SPACE", "FCC clears 1m SpaceX satellites", "Data-centre constellation approved; astronomers wary.", "satellite"),
    ("CHESS", "Gukesh, Sindarov draw Game 3", "World title duel in Geneva: 60 moves, honours even.", "chess"),
    ("INDIA", "18 years since 26/11", "Mumbai honours the 2008 attack victims.", "candle"),
]

BRIEFS = [
    "EU budget summit stalls over $1.76tn plan, $49bn loan",
    "Judges urge dropping top Netanyahu bribery charge",
    "Kim Jong Un vows more nuclear weapons",
    "Nasdaq nears bear market as AI shares sell off",
    "Jensen Huang returns as Nvidia chief amid scrutiny",
    "Poundland collapses; 11,000 jobs at risk",
    "UK net migration falls to 77,000, lowest since 1997",
    "UK-EU treaties published with 10-year exit clause",
    "Spain votes Sunday with the right favoured",
    "Brazil pulls ambassador from Argentina for good",
    "Venezuela to lift ban on opposition politicians",
    "Judge blocks Trump's birthright citizenship limits",
    "Myanmar rejects parts of ICJ genocide ruling",
    "US-backed group buys Lukoil's overseas assets",
    "Iran oil income seen at zero under US blockade",
    "Hong Kong marks a year since fire killed 168",
    "Australia signs security pact with Solomons",
    "Bangladesh garment workers strike over pay",
    "Nepal starts declaring flood missing dead",
    "Bears stun Lions 39-35 on last-gasp TD",
    "Miss Universe: Puerto Rico's Barreto wins",
]

NUMBERS = [
    ("800,000+", "US homes dark"),
    ("31", "killed in Cairo"),
    ("12,000+", "Ebola in Congo"),
    ("1,000,000", "satellites OK'd"),
    ("77,000", "UK net migration"),
    ("60", "moves, Game 3"),
    ("18 yrs", "since 26/11"),
    ("123", "stories tracked"),
]

REGIONS = [("N. America", 9), ("Europe", 9), ("Asia", 7), ("Middle East", 5),
           ("Africa", 3), ("S. America", 2), ("Oceania", 1)]
FIELDS = [("Politics", 9), ("Economy", 6), ("Conflict", 5), ("Disaster", 3),
          ("Society", 3), ("Other", 10)]

PINS = [("KUWAIT", 0.63, 0.44), ("KYIV", 0.56, 0.24), ("CAIRO", 0.56, 0.47),
        ("GAZA", 0.585, 0.36), ("GENEVA", 0.50, 0.30), ("MUMBAI", 0.71, 0.50),
        ("BEIJING", 0.80, 0.30), ("JAKARTA", 0.80, 0.62), ("NEW YORK", 0.20, 0.30),
        ("LONDON", 0.46, 0.22), ("RIO", 0.27, 0.82), ("SYDNEY", 0.92, 0.88)]


def paint_map(draw, x, y, w, h):
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=(222, 232, 228),
                   outline=RULE, width=1)
    land = (198, 178, 138)

    def poly(fracs):
        pts = [(x + int(fx * w), y + int(fy * h)) for fx, fy in fracs]
        draw.polygon(pts, fill=land)

    poly([(0.05, 0.22), (0.27, 0.12), (0.34, 0.30), (0.27, 0.58),
          (0.16, 0.68), (0.07, 0.48)])
    poly([(0.21, 0.70), (0.29, 0.68), (0.33, 0.92), (0.28, 0.98),
          (0.23, 0.95)])
    poly([(0.42, 0.24), (0.53, 0.18), (0.57, 0.40), (0.52, 0.55),
          (0.44, 0.48)])
    poly([(0.52, 0.58), (0.61, 0.55), (0.64, 0.80), (0.60, 0.98),
          (0.53, 0.92)])
    poly([(0.62, 0.20), (0.89, 0.12), (0.96, 0.36), (0.89, 0.62),
          (0.75, 0.64), (0.64, 0.45)])
    poly([(0.89, 0.82), (0.96, 0.80), (0.97, 0.95), (0.92, 0.97)])
    fnt = font(SANS_B, 8)
    for label, fx, fy in PINS:
        px = x + int(fx * w)
        py = y + int(fy * h)
        draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED,
                     outline=(255, 255, 255), width=1)
        draw.text((px + 5, py - 5), label, font=fnt, fill=INK)


def paint():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, W - 1, 7], fill=RED)

    draw.text((512, 16), "THE WORLD TODAY", font=font(SERIF, 56),
              fill=INK, anchor="ma")
    draw.line([(24, 86), (1000, 86)], fill=INK, width=2)
    draw.text((512, 94), "THURSDAY  \u2014  26 NOVEMBER 2026", font=font(SANS_B, 25),
              fill=RED, anchor="ma")
    draw.text((512, 126), "ONE DAY  \u00b7  ONE IMAGE  \u00b7  36 STORIES, AS THEY HAPPENED",
              font=font(SANS_B, 12), fill=INK_SOFT, anchor="ma")

    hy = 152
    hw = 312
    hh = 150
    for idx, (tag, head, deck, scene) in enumerate(HEROES):
        hx = 24 + idx * (hw + 20)
        draw.rectangle([hx, hy, hx + hw - 1, hy + hh - 1], fill=CARD,
                       outline=RULE, width=1)
        SCENES[scene](draw, hx + 1, hy + 1, hw - 2, 62)
        draw.rectangle([hx + 8, hy + 70, hx + 8 + draw.textlength(tag, font=font(SANS_B, 10)) + 12, hy + 88],
                       fill=RED)
        draw.text((hx + 14, hy + 72), tag, font=font(SANS_B, 10),
                  fill=(255, 255, 255))
        draw_wrapped(draw, hx + 10, hy + 90, head, font(SANS_B, 14), hw - 20,
                     INK, 17)
        draw_wrapped(draw, hx + 10, hy + 124, deck, font(SANS, 11), hw - 20,
                     INK_SOFT, 12)

    draw.text((24, 312), "THE DAY IN PICTURES", font=font(SANS_B, 13), fill=INK)
    draw.text((1000, 312), "TWELVE SCENES", font=font(SANS_B, 13), fill=RED,
              anchor="ra")
    draw.line([(24, 330), (1000, 330)], fill=INK, width=1)

    cw = 238
    ch = 102
    for idx, (tag, head, deck, scene) in enumerate(CARDS):
        row = idx // 4
        col = idx % 4
        cx = 24 + col * (cw + 8)
        cy = 338 + row * (ch + 8)
        tint = TINTS[idx % len(TINTS)]
        draw.rectangle([cx, cy, cx + cw - 1, cy + ch - 1], fill=CARD,
                       outline=RULE, width=1)
        SCENES[scene](draw, cx + 1, cy + 1, cw - 2, 34)
        draw.text((cx + 8, cy + 37), tag, font=font(SANS_B, 9), fill=RED)
        draw_wrapped(draw, cx + 8, cy + 49, head, font(SANS_B, 12), cw - 16,
                     INK, 13)
        draw_wrapped(draw, cx + 8, cy + 75, deck, font(SANS, 10), cw - 16,
                     INK_SOFT, 11)

    my = 668
    draw.text((24, my), "WHERE THE DAY HAPPENED", font=font(SANS_B, 13), fill=INK)
    draw.text((600, my), "THE COUNT", font=font(SANS_B, 13), fill=INK)
    draw.line([(24, my + 18), (1000, my + 18)], fill=INK, width=1)
    paint_map(draw, 24, my + 26, 560, 122)
    tx = 600
    ty = my + 26
    draw.text((tx, ty), "BY REGION", font=font(SANS_B, 11), fill=RED)
    yy = ty + 18
    for label, count in REGIONS:
        draw.text((tx, yy), label, font=font(SANS, 11), fill=INK)
        draw.text((tx + 112, yy), str(count), font=font(SANS_B, 11), fill=INK,
                  anchor="ra")
        yy += 14
    draw.text((tx + 130, ty), "BY FIELD", font=font(SANS_B, 11), fill=RED)
    yy = ty + 18
    for label, count in FIELDS:
        draw.text((tx + 130, yy), label, font=font(SANS, 11), fill=INK)
        draw.text((tx + 242, yy), str(count), font=font(SANS_B, 11), fill=INK,
                  anchor="ra")
        yy += 14
    draw.text((tx + 268, ty), "TOTAL", font=font(SANS_B, 11), fill=RED)
    draw.text((tx + 268, ty + 18), "36", font=font(SERIF, 30), fill=INK)
    draw.text((tx + 268, ty + 52), "stories", font=font(SANS, 11), fill=INK_SOFT)
    draw.text((tx + 268, ty + 68), "7 regions", font=font(SANS, 11), fill=INK_SOFT)
    draw.text((tx + 268, ty + 84), "10 fields", font=font(SANS, 11), fill=INK_SOFT)

    ny = 824
    draw.text((24, ny), "THE DAY IN NUMBERS", font=font(SANS_B, 13), fill=INK)
    draw.line([(24, ny + 18), (1000, ny + 18)], fill=INK, width=1)
    bw = 118
    for idx, (value, label) in enumerate(NUMBERS):
        bx = 24 + idx * (bw + 2)
        draw.rectangle([bx, ny + 26, bx + bw - 1, ny + 26 + 44], fill=CARD,
                       outline=RULE, width=1)
        draw.text((bx + bw // 2, ny + 30), value, font=font(SANS_B, 16),
                  fill=RED, anchor="ma")
        draw.text((bx + bw // 2, ny + 52), label, font=font(SANS, 9),
                  fill=INK_SOFT, anchor="ma")

    by = 902
    draw.text((24, by), "MORE FROM THE DAY", font=font(SANS_B, 13), fill=INK)
    draw.line([(24, by + 18), (1000, by + 18)], fill=INK, width=1)
    colw = 320
    for idx, brief in enumerate(BRIEFS):
        col = idx // 7
        row = idx % 7
        bx = 24 + col * (colw + 8)
        bny = by + 26 + row * 11
        draw.text((bx, bny), str(idx + 16), font=font(SANS_B, 10), fill=RED)
        draw.text((bx + 22, bny), brief, font=font(SANS, 10), fill=INK)

    draw.line([(24, 1008), (1000, 1008)], fill=RULE, width=1)
    draw.text((24, 1012),
              "All events first reported Thursday 26 November 2026  \u00b7  Sources: BBC, Al Jazeera, Reuters, AP, Guardian, DW, UPI, AFP",
              font=font(SANS, 9), fill=INK_SOFT)
    return img


def main():
    img = paint()
    out = os.path.join(HERE, "entry.png")
    img.save(out, format="PNG", optimize=True)
    size = os.path.getsize(out)
    print("wrote", out, size, "bytes")


if __name__ == "__main__":
    main()
