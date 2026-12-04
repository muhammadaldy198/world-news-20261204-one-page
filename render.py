#!/usr/bin/env python3
"""Render one 1024x1024 broadsheet image summing up Friday 4 December 2026.

Scenes, icons and the strait inset are plain authored geometry on a
fixed grid; text sizes are chosen to stay legible at thumbnail scale.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

S = 2
W = H = 1024
FD = "/usr/share/fonts/truetype/liberation/"
SERIF_B = FD + "LiberationSerif-Bold.ttf"
SERIF_I = FD + "LiberationSerif-Italic.ttf"
SANS_B = FD + "LiberationSans-Bold.ttf"
SANS = FD + "LiberationSans-Regular.ttf"
SANS_I = FD + "LiberationSans-Italic.ttf"

PAPER = (247, 243, 234)
INK = (24, 24, 28)
MUTED = (92, 90, 86)
RED = (178, 34, 34)
NAVY = (27, 52, 92)
TEAL = (13, 110, 110)
AMBER = (196, 110, 12)
PLUM = (106, 44, 104)
GREEN = (46, 110, 58)
SLATE = (62, 74, 92)
BROWN = (128, 74, 32)


def font(path, size):
    return ImageFont.truetype(path, int(size * S))


def sc(box):
    return tuple(v * S for v in box)


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), PAPER)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def rect(self, box, fill=None, outline=None, width=1):
        self.d.rectangle(sc(box), fill=fill, outline=outline,
                         width=int(width * S))

    def line(self, pts, fill=INK, width=1):
        self.d.line([(x * S, y * S) for x, y in pts], fill=fill,
                    width=int(width * S), joint="curve")

    def poly(self, pts, fill=None, outline=None, width=1):
        p = [(x * S, y * S) for x, y in pts]
        if fill:
            self.d.polygon(p, fill=fill)
        if outline:
            self.d.line(p + [p[0]], fill=outline, width=int(width * S),
                        joint="curve")

    def ellipse(self, box, fill=None, outline=None, width=1):
        self.d.ellipse(sc(box), fill=fill, outline=outline,
                       width=int(width * S))

    def text(self, xy, s, fnt, fill=INK, anchor="la", spacing=2):
        self.d.multiline_text((xy[0] * S, xy[1] * S), s, font=fnt,
                              fill=fill, anchor=anchor,
                              spacing=int(spacing * S))

    def text_w(self, s, fnt):
        return self.d.textlength(s, font=fnt) / S

    def wrap(self, s, fnt, max_w):
        words, lines, cur = s.split(), [], ""
        for w in words:
            trial = (cur + " " + w).strip()
            if self.text_w(trial, fnt) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, fnt, max_w, leading, fill=INK, max_lines=99):
        lines = self.wrap(s, fnt, max_w)[:max_lines]
        for i, ln in enumerate(lines):
            self.text((x, y + i * leading), ln, fnt, fill=fill)
        return y + len(lines) * leading


# ---------------------------------------------------------------- scenes
def scene_papua(c, x0, y0, x1, y1):
    """Highland valley town: layered ranges, rooftops, smoke, tents."""
    bands = [(86, 118, 140), (116, 142, 150), (152, 168, 152),
             (196, 188, 146)]
    bh = (y1 - y0) / len(bands)
    for i, col in enumerate(bands):
        c.rect((x0, y0 + i * bh, x1, y0 + (i + 1) * bh + 1), fill=col)
    c.ellipse((x0 + 428, y0 + 22, x0 + 486, y0 + 80),
              fill=(250, 226, 160, 200))
    # far range
    c.poly([(x0, y0 + 150), (x0 + 90, y0 + 84), (x0 + 168, y0 + 132),
            (x0 + 258, y0 + 70), (x0 + 348, y0 + 126), (x0 + 436, y0 + 88),
            (x1, y0 + 140), (x1, y1), (x0, y1)], fill=(74, 104, 96))
    # near ridge
    c.poly([(x0, y0 + 196), (x0 + 120, y0 + 150), (x0 + 250, y0 + 188),
            (x0 + 380, y0 + 146), (x1, y0 + 190), (x1, y1), (x0, y1)],
           fill=(52, 88, 66))
    # valley floor
    c.rect((x0, y1 - 92, x1, y1), fill=(112, 128, 84))
    # town rooftops
    houses = [(36, 0), (96, 8), (158, -4), (222, 6), (286, 0), (350, 8),
              (414, -2)]
    for dx, dy in houses:
        hx, hy = x0 + dx, y1 - 118 + dy
        c.rect((hx, hy + 16, hx + 46, hy + 44), fill=(232, 222, 200),
               outline=(60, 58, 52), width=1)
        c.poly([(hx - 4, hy + 18), (hx + 23, hy), (hx + 50, hy + 18)],
               fill=(150, 74, 52), outline=(60, 58, 52), width=1)
        c.rect((hx + 8, hy + 26, hx + 17, hy + 36), fill=(90, 110, 124))
        c.rect((hx + 28, hy + 26, hx + 37, hy + 36), fill=(90, 110, 124))
    # two smoke columns from the town
    for base_x, lean in [(x0 + 180, -34), (x0 + 372, 26)]:
        for i in range(13):
            t = i / 12
            cx = base_x + lean * t + 8 * math.sin(t * 5.4)
            cy = y1 - 128 - 104 * t
            r = 8 + 20 * t
            shade = int(52 + 62 * t)
            c.ellipse((cx - r, cy - r * 0.76, cx + r, cy + r * 0.76),
                      fill=(shade, shade, shade + 4, 200))
    # road with people walking away, bundles on heads
    c.poly([(x0 + 150, y1), (x0 + 300, y1 - 74), (x0 + 344, y1 - 74),
            (x0 + 268, y1)], fill=(168, 152, 120))
    for i in range(7):
        t = i / 6
        px = x0 + 322 - 96 * t + (10 if i % 2 else -8)
        py = y1 - 80 + 62 * t
        c.ellipse((px - 4, py - 14, px + 4, py - 6), fill=(40, 36, 34))
        c.line([(px, py - 6), (px, py + 6)], fill=(40, 36, 34), width=3)
        c.line([(px, py + 6), (px - 5, py + 14)], fill=(40, 36, 34), width=2)
        c.line([(px, py + 6), (px + 5, py + 14)], fill=(40, 36, 34), width=2)
        c.ellipse((px - 7, py - 21, px + 7, py - 13),
                  fill=[(196, 84, 60), (64, 110, 160), (220, 180, 80)][i % 3])
    # relief tents foreground
    for dx in (28, 96, 404, 462):
        tx, ty = x0 + dx, y1 - 52
        c.poly([(tx, ty + 34), (tx + 24, ty), (tx + 48, ty + 34)],
               fill=(238, 234, 222), outline=(90, 88, 80), width=1)
        c.poly([(tx + 16, ty + 34), (tx + 24, ty + 16), (tx + 32, ty + 34)],
               fill=(70, 74, 78))
    c.rect((x0, y1 - 30, x0 + 286, y1), fill=(16, 18, 24, 215))
    c.text((x0 + 12, y1 - 15), "WAMENA, PAPUA  ·  FRI UPDATE 13:50 WIT",
           font(SANS_B, 13.5), fill=(250, 248, 242), anchor="lm")


def mini_hormuz(c, x, y):
    c.rect((x, y, x + 76, y + 58), fill=(196, 222, 236),
           outline=(120, 140, 155), width=1)
    c.poly([(x, y), (x + 76, y), (x + 76, y + 16), (x + 44, y + 24),
            (x + 20, y + 18), (x, y + 26)], fill=(226, 205, 160))
    c.poly([(x, y + 58), (x + 76, y + 58), (x + 76, y + 40),
            (x + 40, y + 44), (x + 14, y + 38), (x, y + 46)],
           fill=(214, 190, 140))
    c.line([(x + 6, y + 36), (x + 34, y + 33), (x + 70, y + 30)],
           fill=RED, width=2)
    for mx, my in [(22, 35), (40, 33), (58, 31)]:
        c.ellipse((x + mx - 3, y + my - 3, x + mx + 3, y + my + 3),
                  fill=INK)
        for a in range(0, 360, 60):
            c.line([(x + mx, y + my),
                    (x + mx + 6 * math.cos(math.radians(a)),
                     y + my + 6 * math.sin(math.radians(a)))],
                   fill=INK, width=1)
    c.text((x + 38, y + 8), "IRAN", font(SANS_B, 9), anchor="mm")
    c.text((x + 38, y + 51), "OMAN", font(SANS_B, 9), anchor="mm")


def icon(c, kind, cx, cy, col):
    c.ellipse((cx - 21, cy - 21, cx + 21, cy + 21), fill=col)
    wht = (250, 248, 242)
    if kind == "candle":
        c.rect((cx - 5, cy - 2, cx + 5, cy + 13), fill=wht)
        c.ellipse((cx - 4, cy - 14, cx + 4, cy - 3), fill=(250, 200, 90))
    elif kind == "chart":
        c.line([(cx - 13, cy - 11), (cx - 4, cy - 3), (cx + 3, cy - 7),
                (cx + 12, cy + 8)], fill=wht, width=3)
        c.poly([(cx + 12, cy + 8), (cx + 5, cy + 8), (cx + 12, cy + 1)],
               fill=wht)
        c.line([(cx - 13, cy + 13), (cx + 13, cy + 13)], fill=wht, width=2)
    elif kind == "coin":
        c.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), outline=wht,
                  width=3)
        c.text((cx, cy + 1), "B", font(SANS_B, 17), fill=wht, anchor="mm")
    elif kind == "cross":
        c.rect((cx - 4, cy - 13, cx + 4, cy + 13), fill=wht)
        c.rect((cx - 13, cy - 4, cx + 13, cy + 4), fill=wht)
    elif kind == "base":
        for dx, dy in [(-10, 6), (0, -4), (10, 6)]:
            c.rect((cx + dx - 6, cy + dy, cx + dx + 6, cy + dy + 9),
                   outline=wht, width=2)
            c.poly([(cx + dx - 7, cy + dy), (cx + dx, cy + dy - 6),
                    (cx + dx + 7, cy + dy)], fill=wht)
    elif kind == "plane":
        c.poly([(cx - 14, cy + 8), (cx + 14, cy - 10), (cx + 4, cy + 10),
                (cx, cy + 2)], fill=wht)
    elif kind == "wheat":
        c.line([(cx, cy + 13), (cx, cy - 12)], fill=wht, width=3)
        for i in range(4):
            yy = cy + 6 - i * 6
            c.line([(cx, yy), (cx - 8, yy - 6)], fill=wht, width=3)
            c.line([(cx, yy), (cx + 8, yy - 6)], fill=wht, width=3)


# ---------------------------------------------------------------- layout
CARDS = [
    ("STRAIT OF HORMUZ", "Tankers mined, Iran says",
     "3 hit, 2 back",
     "IRGC: three exploded overnight, two north of Khasab, one in "
     "the east; two more turned back.",
     "IRGC via Reuters/AP, Dec 4 · unverified, ships unnamed",
     RED, "map"),
    ("KYIV · DAY OF MOURNING", "Kyiv mourns 14 dead",
     "88+ injured",
     "Flags lowered for Dec 2\u20133 strikes; 14 killed. Odesa hit "
     "again Friday: five injured.",
     "Kyiv prosecutor / officials, Dec 4 · tolls differ by office",
     SLATE, "candle"),
    ("WASHINGTON · JOBS", "U.S. payrolls turn negative",
     "\u22126,000",
     "November jobs vs +86,000 expected; unemployment 4.0% as "
     "178,000 left the labour force. Sep\u2013Oct revised down 78,000.",
     "BLS report released Dec 4, 08:30 ET · Fed meets Dec 8\u20139",
     NAVY, "chart"),
    ("MARKETS · CRYPTO", "Bitcoin at a 28-month low",
     "$50,001",
     "Intraday low Friday, ~60% below Oct 2025 peak, after an NSA "
     "post-quantum encryption warning.",
     "Reuters / CoinMetrics, Dec 4 · $4bn losses realised Dec 3",
     AMBER, "coin"),
    ("GAZA · HOSPITALS", "Fuel for days, not weeks",
     "26 facilities",
     "UN: four referral hospitals risk empty tanks in 7 days; 570 "
     "suspected meningitis cases.",
     "UN / WHO briefing, Dec 4 · fuel allocations halted Dec 2",
     TEAL, "cross"),
    ("NATO\u2019S NORTHERN FLANK", "Russia builds up near Finland",
     "5 sites",
     "Satellite imagery: military town, troop housing, training "
     "grounds to the Arctic.",
     "Reuters imagery review, Dec 4 · forest cleared at Novaya Vilga",
     PLUM, "base"),
    ("CARACAS · RETURN", "Gonz\u00e1lez home from exile",
     "27 months",
     "Recognised 2024 winner lands to Machado and supporters, "
     "presses for an election date.",
     "NPR / AP, Dec 4 · exile spent in Spain",
     GREEN, "plane"),
    ("SUDAN · HUNGER", "19 million face acute hunger",
     "19m people",
     "Guterres condemns drone strike on Nyala aid guesthouse; "
     "staff inside unharmed.",
     "UN chief, Dec 4 · strike overnight Dec 2\u20133, perpetrator unnamed",
     BROWN, "wheat"),
]

DETAILS = [
    "No UKMTO warning by early Friday.",
    "UN: among Kyiv\u2019s most intense attacks since 2022.",
    "Health +17,000; transport shed the most.",
    "ETF outflows $716m on Dec 3 alone.",
    "70% infants; surgery, oxygen halved.",
    "Tens of thousands more troops possible.",
    "Delcy Rodr\u00edguez remains acting president.",
    "\u201cWe are not a legitimate target.\u201d \u2014 UN coordinator",
]


def card(c, x, y, w, h, data, detail=""):
    kicker, head, big, body, source, col, kind = data
    c.rect((x, y, x + w, y + h), fill=(255, 253, 248),
           outline=(198, 192, 180), width=1)
    c.rect((x, y, x + w, y + 7), fill=col)
    pad = 14
    c.text((x + pad, y + 16), kicker, font(SANS_B, 11.5), fill=col)
    if kind == "map":
        mini_hormuz(c, x + w - 90, y + 34)
        head_w = w - 2 * pad - 84
    else:
        icon(c, kind, x + w - 36, y + 44, col)
        head_w = w - 2 * pad - 52
    hy = c.para(x + pad, y + 34, head, font(SERIF_B, 21), head_w, 24,
                max_lines=3)
    by = max(hy + 2, y + 94)
    c.text((x + pad, by), big, font(SERIF_B, 29), fill=col)
    ey = c.para(x + pad, by + 36, body, font(SANS, 13.5), w - 2 * pad, 17,
                fill=(40, 40, 44), max_lines=3)
    if detail:
        c.para(x + pad, ey + 4, detail, font(SERIF_I, 13), w - 2 * pad,
               16, fill=(70, 66, 60), max_lines=2)
    c.line([(x + pad, y + h - 34), (x + w - pad, y + h - 34)],
           fill=(210, 204, 192), width=1)
    c.para(x + pad, y + h - 28, source, font(SANS_I, 10.5), w - 2 * pad,
           13, fill=MUTED, max_lines=2)


def build():
    c = Canvas()
    M = 28
    c.rect((M, 22, W - M, 26), fill=INK)
    c.text((M, 34), "THE WORLD IN ONE PAGE", font(SANS_B, 13), fill=RED)
    c.text((W - M, 34), "LEAD + EIGHT CARDS · SOURCES ON EVERY CARD",
           font(SANS_B, 13), fill=MUTED, anchor="ra")
    c.text((M, 52), "Friday, 4 December 2026", font(SERIF_B, 41))
    c.text((W - M, 66), "all stories dated Dec 4\nunless labelled",
           font(SANS_I, 12.5), fill=MUTED, anchor="ra", spacing=3)
    c.rect((M, 104, W - M, 107), fill=INK)

    ly0, ly1 = 118, 404
    scene_papua(c, M, ly0, M + 520, ly1)
    tx = M + 540
    c.text((tx, ly0 + 2), "PAPUA, INDONESIA · UNREST SINCE TUESDAY",
           font(SANS_B, 13), fill=RED)
    hy = c.para(tx, ly0 + 22, "Papua unrest: 62 dead, 11,000 displaced",
                font(SERIF_B, 33), W - M - tx, 37, max_lines=3)
    c.para(tx, hy + 8,
           "Police updated the toll on Friday: 39 of the dead were in "
           "Wamena and 69 people were injured. Violence followed Dec 1 "
           "independence-anniversary rallies and a false online report "
           "that 18 Papuan students had died in Kendari; one student "
           "was killed in a dormitory attack.",
           font(SANS, 15), W - M - tx, 20, fill=(40, 40, 44), max_lines=6)
    chips = [("62", "DEAD"), ("69", "INJURED"), ("11,000+", "DISPLACED")]
    cw = (W - M - tx - 16) / 3
    for i, (num, lab) in enumerate(chips):
        cx0 = tx + i * (cw + 8)
        c.rect((cx0, ly1 - 70, cx0 + cw, ly1 - 24), fill=(24, 24, 28))
        c.text((cx0 + cw / 2, ly1 - 66), num, font(SERIF_B, 21),
               fill=(250, 248, 242), anchor="ma")
        c.text((cx0 + cw / 2, ly1 - 40), lab, font(SANS_B, 10),
               fill=(220, 180, 120), anchor="ma")
    c.text((tx, ly1 - 14),
           "Indonesian police, Dec 4 · Amnesty seeks independent inquiry",
           font(SANS_I, 11), fill=MUTED)

    gx, gy, gw, gh, gap = M, 412, 236, 248, 8
    for i, data in enumerate(CARDS):
        col, row = i % 4, i // 4
        card(c, gx + col * (gw + gap), gy + row * (gh + gap), gw, gh,
             data, DETAILS[i])

    fy = gy + 2 * gh + gap + 12
    c.rect((M, fy, W - M, 996), fill=(24, 24, 28))
    c.text((M + 14, fy + 8), "ALSO DEC 4", font(SANS_B, 12),
           fill=(220, 180, 120))
    c.para(M + 14, fy + 26,
           "Sarov blast kills 5 at Russia\u2019s nuclear centre; officials "
           "say non-nuclear site, radiation normal (Thu evening)  ·  "
           "Eisenkot races Sunday deadline to replace Netanyahu  ·  "
           "Canada admits 2030 climate target will be missed (Dec 3).",
           font(SANS, 13), W - 2 * M - 28, 16, fill=(246, 243, 236),
           max_lines=2)

    out = c.img.resize((W, H), Image.LANCZOS)
    here = os.path.dirname(os.path.abspath(__file__))
    out.save(os.path.join(here, "entry.png"), optimize=True)
    print("wrote entry.png", out.size)


if __name__ == "__main__":
    build()
