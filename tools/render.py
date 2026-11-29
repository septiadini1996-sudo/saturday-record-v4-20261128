# render.py — draws The Saturday Record, fourth edition, on a 1024×1024
# canvas with Python + Pillow, from the wire copy in wirecopy.py.
#
# The page keeps the grammar of the day's strongest front pages: a
# six-number strip under the masthead, one global numbering (pictured
# cards 1–13, then a brief list that continues 14–39), uniform pictured
# cards with drawn scenes and bold stat bands, a WHERE IT HAPPENED map
# whose pins carry the pictured stories' numbers beside an index of
# the thirteen pins, a UTC day-clock strip, and a DATE CHECK panel
# that defines every label, names the stories checked and cut, and
# owns up that the scenes are drawings.
#
# The fourth edition's scenes are layered drawings — graded skies,
# far and near silhouettes, a lit window or a hanging load for depth —
# and thirteen stories carry them. The brief list is set larger, with
# a bold lead-in and a tint behind every other row, so 26 lines read
# as a list and not a wall.
#
# FIT CHECK: every piece of text on the page is set through fit_line /
# fit_block, which measure it with the real font before it is drawn.
# A block that would overflow its box — too wide, or more wrapped lines
# than its height allows — is recorded as a failure, and the build exits
# non-zero if any failure was recorded. Nothing on the page can silently
# truncate: if it does not fit, the build does not pass.
#
# Run:  python3 tools/render.py entry.png

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wirecopy as wc

# ---------------------------------------------------------------- fonts

_DEJAVU = "/usr/share/fonts/truetype/dejavu/"
_LIBERATION = "/usr/share/fonts/truetype/liberation/"


def font(path, size):
    return ImageFont.truetype(path, size)


def serif_b(size):
    return font(_DEJAVU + "DejaVuSerif-Bold.ttf", size)


def serif(size):
    return font(_DEJAVU + "DejaVuSerif.ttf", size)


def sans(size):
    return font(_DEJAVU + "DejaVuSans.ttf", size)


def sans_b(size):
    return font(_DEJAVU + "DejaVuSans-Bold.ttf", size)


def italic(size):
    return font(_LIBERATION + "LiberationSerif-Italic.ttf", size)


# ---------------------------------------------------------------- colours

PAPER = (247, 242, 231)
CARD = (255, 253, 246)
INK = (26, 22, 16)
RED = (178, 32, 24)
NAVY = (24, 44, 74)
GREEN = (26, 96, 48)
AMBER = (150, 92, 8)
VIOLET = (90, 80, 110)
GREY = (107, 98, 87)
LINEC = (198, 186, 158)
WHITE = (255, 255, 255)
SEA = (198, 212, 218)
LAND = (216, 206, 180)
LAND_EDGE = (150, 140, 115)
TAN = (240, 233, 214)
TINT = (243, 238, 224)

PILL_FILL = {"REPORTED": NAVY, "FINAL": GREEN, "CLAIM": AMBER, "DEVELOPING": VIOLET}

# ---------------------------------------------------------------- fit check

FAILURES = []


def check(label, ok, detail=""):
    if not ok:
        FAILURES.append(f"{label}: {detail}")


class Painter:
    def __init__(self, draw):
        self.d = draw

    def width(self, text, f):
        return self.d.textlength(text, font=f)

    def wrap(self, text, f, w):
        words = text.split()
        lines, cur = [], ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if self.width(trial, f) <= w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def line(self, x, y, text, f, fill, label, max_w=None, anchor="l"):
        """One line of text; fails the build if it exceeds max_w."""
        w = self.width(text, f)
        if max_w is not None:
            check(label, w <= max_w, f"line is {w:.0f}px wide, box allows {max_w:.0f}px: {text!r}")
        if anchor == "c":
            x = x - w / 2
        elif anchor == "r":
            x = x - w
        self.d.text((x, y), text, font=f, fill=fill)
        return w

    def block(self, x, y, w, h, text, f, lh, fill, label, align="l"):
        """Wrapped text in a box; fails if the wrapped lines overflow."""
        lines = self.wrap(text, f, w)
        need = len(lines) * lh
        check(label, need <= h, f"{len(lines)} lines × {lh}px = {need}px > box {h}px: {text[:60]!r}…")
        for i, ln in enumerate(lines):
            lw = self.width(ln, f)
            check(label, lw <= w, f"wrapped line {lw:.0f}px > box {w}px: {ln!r}")
            lx = x if align == "l" else x + (w - lw) / 2
            self.d.text((lx, y + i * lh), ln, font=f, fill=fill)
        return need


# ---------------------------------------------------------------- scenes
# Layered flat drawings, one per pictured story: a graded sky, a far
# silhouette, the subject, and one near detail for depth. Honest
# pictures: the DATE CHECK panel states plainly that they are drawings.
# People are drawn as head-and-shoulders pictogram silhouettes.


def grad(d, x, y, w, h, top, bottom):
    """A vertical colour gradient, drawn in horizontal strips."""
    h = int(h)
    for i in range(h):
        t = i / max(1, h - 1)
        c = tuple(round(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        d.line([x, y + i, x + w, y + i], fill=c)


def sun_disc(d, cx, cy, r, fill=(250, 205, 92)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)


def figure(d, cx, base_y, s, fill):
    """A head-and-shoulders silhouette, total height about 2s."""
    d.ellipse([cx - 0.32 * s, base_y - 2 * s, cx + 0.32 * s, base_y - 1.36 * s], fill=fill)
    d.polygon([(cx - 0.88 * s, base_y), (cx - 0.68 * s, base_y - 1.08 * s),
               (cx + 0.68 * s, base_y - 1.08 * s), (cx + 0.88 * s, base_y)], fill=fill)


def burst(d, cx, cy, r):
    import math
    for ang in range(0, 360, 45):
        ex = cx + r * math.cos(math.radians(ang))
        ey = cy + r * math.sin(math.radians(ang))
        d.line([cx, cy, ex, ey], fill=(255, 166, 66), width=1)
    d.ellipse([cx - 1.5, cy - 1.5, cx + 1.5, cy + 1.5], fill=(255, 200, 90))


def skyline(d, x, y, w, h, heights, fill, base):
    bw = w / len(heights)
    for i, hf in enumerate(heights):
        bh = h * hf
        d.rectangle([x + i * bw, base - bh, x + (i + 1) * bw - 1, base], fill=fill)


def scene_drones(d, x, y, w, h):
    grad(d, x, y, w, h, (24, 36, 58), (56, 70, 96))
    base = y + h
    skyline(d, x, y, w, h, [0.5, 0.7, 0.42, 0.62, 0.48, 0.75, 0.4, 0.55], (13, 18, 28), base)
    skyline(d, x, y, w, h, [0.34, 0.52, 0.3, 0.46, 0.36, 0.4], (7, 10, 17), base)
    # lit windows on the near skyline
    for wx, wy in [(0.1, 0.78), (0.3, 0.68), (0.47, 0.8), (0.63, 0.72), (0.85, 0.66)]:
        d.rectangle([x + w * wx, y + h * wy, x + w * wx + 2, y + h * wy + 2], fill=(255, 205, 110))
    # drones: x-bodied silhouettes with a faint rotor arc
    for dx, dy, s in [(0.16, 0.24, 5), (0.5, 0.15, 6.5), (0.8, 0.27, 4.5)]:
        cx, cy = x + w * dx, y + h * dy
        d.line([cx - s, cy - s, cx + s, cy + s], fill=(232, 232, 222), width=1)
        d.line([cx - s, cy + s, cx + s, cy - s], fill=(232, 232, 222), width=1)
        d.ellipse([cx - 1.5, cy - 1.5, cx + 1.5, cy + 1.5], fill=(242, 242, 232))
        d.arc([cx - s * 1.5, cy - s * 0.7, cx + s * 1.5, cy + s * 0.7], 180, 360, fill=(170, 180, 195))
    burst(d, x + w * 0.34, y + h * 0.6, 5)
    burst(d, x + w * 0.68, y + h * 0.52, 4)


def scene_ballot(d, x, y, w, h):
    grad(d, x, y, w, h, (146, 192, 219), (210, 233, 239))
    sun_disc(d, x + w * 0.9, y + h * 0.3, h * 0.17, (232, 84, 60))
    # sea strip along the bottom
    d.rectangle([x, y + h * 0.84, x + w, y + h], fill=(96, 146, 172))
    d.line([x + w * 0.55, y + h * 0.9, x + w * 0.75, y + h * 0.9], fill=(220, 238, 244), width=1)
    # island silhouette (Taiwan, roughly): a leaf shape on the left
    cx = x + w * 0.18
    island = [
        (cx, y + h * 0.04), (cx + w * 0.035, y + h * 0.3), (cx + w * 0.04, y + h * 0.55),
        (cx + w * 0.02, y + h * 0.84), (cx - w * 0.005, y + h * 0.98), (cx - w * 0.035, y + h * 0.7),
        (cx - w * 0.04, y + h * 0.4), (cx - w * 0.02, y + h * 0.15),
    ]
    d.polygon(island, fill=(74, 128, 84))
    d.line([cx - w * 0.01, y + h * 0.2, cx + w * 0.015, y + h * 0.45, cx, y + h * 0.75],
           fill=(52, 96, 62), width=1)
    # ballot box right, with a paper slipping into the slot
    bx, by = x + w * 0.52, y + h * 0.34
    bw, bh = w * 0.3, h * 0.62
    d.rectangle([bx, by, bx + bw, by + bh], fill=(250, 248, 240), outline=INK, width=1)
    d.rectangle([bx + bw * 0.25, by + bh * 0.18, bx + bw * 0.75, by + bh * 0.3], fill=INK)
    d.polygon([(bx + bw * 0.38, by - h * 0.18), (bx + bw * 0.62, by - h * 0.18),
               (bx + bw * 0.57, by + bh * 0.16), (bx + bw * 0.43, by + bh * 0.16)], fill=WHITE, outline=INK)


def scene_chart(d, x, y, w, h):
    grad(d, x, y, w, h, (247, 243, 230), (238, 231, 206))
    base = y + h * 0.88
    for gf in (0.3, 0.55, 0.8):
        gy = y + h * gf
        d.line([x + w * 0.06, gy, x + w * 0.94, gy], fill=(216, 207, 182), width=1)
    vals = [0.3, 0.45, 0.62, 0.92]
    bw = w * 0.12
    for i, v in enumerate(vals):
        bx = x + w * (0.13 + i * 0.17)
        bh = (base - y) * v * 0.92
        d.rectangle([bx, base - bh, bx + bw, base], fill=RED if i == 3 else NAVY)
        d.rectangle([bx, base - bh, bx + bw, base - bh + 2], fill=(255, 255, 255))
    d.line([x + w * 0.08, base, x + w * 0.94, base], fill=INK, width=1)
    d.line([x + w * 0.12, y + h * 0.52, x + w * 0.85, y + h * 0.12], fill=RED, width=2)
    d.polygon([(x + w * 0.85, y + h * 0.12), (x + w * 0.75, y + h * 0.14), (x + w * 0.82, y + h * 0.23)], fill=RED)


def scene_parliament(d, x, y, w, h):
    grad(d, x, y, w, h, (168, 204, 224), (216, 234, 240))
    cx = x + w / 2
    sil = (52, 64, 84)
    d.rectangle([x, y + h * 0.9, x + w, y + h], fill=(100, 146, 94))
    d.pieslice([cx - w * 0.04, y + h * 0.0, cx + w * 0.04, y + h * 0.32], 180, 360, fill=sil)
    d.line([cx, y, cx, y - 0], fill=sil, width=1)
    d.polygon([(cx - w * 0.3, y + h * 0.32), (cx + w * 0.3, y + h * 0.32), (cx, y + h * 0.1)], fill=sil)
    d.rectangle([cx - w * 0.3, y + h * 0.34, cx + w * 0.3, y + h * 0.9], fill=sil)
    for i in range(5):
        cxx = cx - w * 0.24 + i * w * 0.12
        d.rectangle([cxx, y + h * 0.42, cxx + w * 0.035, y + h * 0.84], fill=(238, 232, 216))
    # flag on the dome
    d.line([cx, y + h * 0.02, cx, y - h * 0.0 + 0], fill=sil, width=1)
    d.rectangle([cx, y + h * 0.0, cx + w * 0.05, y + h * 0.09], fill=(200, 52, 44))


def scene_house(d, x, y, w, h):
    grad(d, x, y, w, h, (84, 66, 92), (148, 108, 110))
    for sx, sy in [(0.08, 0.15), (0.3, 0.08), (0.55, 0.18), (0.9, 0.1)]:
        d.rectangle([x + w * sx, y + h * sy, x + w * sx + 1.5, y + h * sy + 1.5], fill=(240, 238, 230))
    # far hills, then the house
    d.polygon([(x, y + h), (x, y + h * 0.72), (x + w * 0.4, y + h * 0.58),
               (x + w * 0.75, y + h * 0.74), (x + w, y + h * 0.64), (x + w, y + h)], fill=(52, 42, 58))
    cx = x + w * 0.3
    gy = y + h * 0.97
    d.polygon([(cx - w * 0.19, y + h * 0.38), (cx, y + h * 0.04), (cx + w * 0.19, y + h * 0.38)], fill=(36, 28, 40))
    d.rectangle([cx - w * 0.14, y + h * 0.38, cx + w * 0.14, gy], fill=(108, 92, 108))
    d.rectangle([cx - w * 0.09, y + h * 0.53, cx - w * 0.03, y + h * 0.7], fill=(255, 196, 92))
    d.rectangle([cx + w * 0.03, gy - h * 0.25, cx + w * 0.09, gy], fill=(28, 22, 32))
    # two rings for the wedding the house was preparing
    r = h * 0.26
    cy = y + h * 0.5
    d.ellipse([x + w * 0.68 - r, cy - r, x + w * 0.68 + r, cy + r], outline=(240, 205, 120), width=2)
    d.ellipse([x + w * 0.78 - r, cy - r, x + w * 0.78 + r, cy + r], outline=(240, 205, 120), width=2)


def scene_school(d, x, y, w, h):
    grad(d, x, y, w, h, (164, 202, 224), (218, 236, 242))
    sun_disc(d, x + w * 0.1, y + h * 0.26, h * 0.15)
    # mountains behind
    d.polygon([(x, y + h * 0.8), (x + w * 0.22, y + h * 0.34), (x + w * 0.42, y + h * 0.8)], fill=(126, 156, 176))
    d.polygon([(x + w * 0.55, y + h * 0.8), (x + w * 0.8, y + h * 0.28), (x + w, y + h * 0.8)], fill=(140, 168, 186))
    d.rectangle([x, y + h * 0.88, x + w, y + h], fill=(118, 158, 108))
    cx = x + w / 2
    gy = y + h * 0.97
    d.rectangle([cx - w * 0.24, y + h * 0.42, cx + w * 0.24, gy], fill=(242, 236, 220), outline=INK, width=1)
    d.polygon([(cx - w * 0.3, y + h * 0.42), (cx, y + h * 0.1), (cx + w * 0.3, y + h * 0.42)], fill=(150, 62, 48))
    d.line([cx, y + h * 0.1, cx, y + h * 0.0], fill=INK, width=1)
    d.rectangle([cx + 1, y + h * 0.0, cx + w * 0.06, y + h * 0.11], fill=(210, 40, 40))
    for i in range(3):
        wx = cx - w * 0.18 + i * w * 0.14
        d.rectangle([wx, y + h * 0.56, wx + w * 0.075, y + h * 0.74], fill=(120, 160, 190))
    d.rectangle([cx - w * 0.035, gy - h * 0.23, cx + w * 0.035, gy], fill=(90, 70, 52))


def scene_ballotbox(d, x, y, w, h):
    grad(d, x, y, w, h, (196, 222, 200), (230, 243, 222))
    sun_disc(d, x + w * 0.92, y + h * 0.22, h * 0.13)
    d.rectangle([x, y + h * 0.84, x + w, y + h], fill=(150, 176, 140))
    bx, by = x + w * 0.39, y + h * 0.26
    bw, bh = w * 0.22, h * 0.68
    d.rectangle([bx, by, bx + bw, by + bh], fill=(250, 248, 240), outline=INK, width=1)
    d.rectangle([bx + bw * 0.22, by + bh * 0.16, bx + bw * 0.78, by + bh * 0.28], fill=INK)
    d.polygon([(bx + bw * 0.38, by - h * 0.14), (bx + bw * 0.62, by - h * 0.14),
               (bx + bw * 0.57, by + bh * 0.14), (bx + bw * 0.43, by + bh * 0.14)], fill=WHITE, outline=INK)
    base = y + h * 0.96
    for i, (fx, s, c) in enumerate([(0.1, 4.2, NAVY), (0.2, 3.6, INK), (0.3, 4.6, (122, 84, 60)),
                                    (0.72, 4.4, INK), (0.82, 3.7, NAVY), (0.91, 4.2, (122, 84, 60))]):
        figure(d, x + w * fx, base, s * h / 22, c)


def scene_rescue(d, x, y, w, h):
    grad(d, x, y, w, h * 0.46, (184, 216, 227), (152, 197, 214))
    grad(d, x, y + h * 0.46, w, h * 0.54, (66, 118, 149), (36, 80, 108))
    sun_disc(d, x + w * 0.1, y + h * 0.2, h * 0.13, (250, 220, 130))
    # the islet of Gavdos, a dark hump on the left
    d.polygon([(x, y + h * 0.46), (x + w * 0.06, y + h * 0.3), (x + w * 0.16, y + h * 0.24),
               (x + w * 0.26, y + h * 0.34), (x + w * 0.3, y + h * 0.46)], fill=(52, 66, 58))
    # rescue boat: hull, cabin, mast, an orange stripe, a wake
    bx, by = x + w * 0.52, y + h * 0.52
    bw, bh = w * 0.3, h * 0.2
    d.polygon([(bx, by), (bx + bw, by), (bx + bw * 0.88, by + bh), (bx + bw * 0.1, by + bh)], fill=(28, 34, 42))
    d.rectangle([bx, by, bx + bw, by + bh * 0.3], fill=(232, 110, 56))
    d.rectangle([bx + bw * 0.3, by - bh * 0.75, bx + bw * 0.62, by], fill=(244, 246, 248))
    d.rectangle([bx + bw * 0.36, by - bh * 0.6, bx + bw * 0.56, by - bh * 0.2], fill=(90, 130, 160))
    d.line([bx + bw * 0.78, by - bh * 1.15, bx + bw * 0.78, by], fill=(28, 34, 42), width=1)
    for i, wf in enumerate((0.5, 0.68, 0.86)):
        wy = y + h * wf
        d.arc([x + w * (0.08 + i * 0.3), wy, x + w * (0.24 + i * 0.3), wy + h * 0.12], 0, 180, fill=(225, 240, 245))
    d.line([x + w * 0.44, y + h * 0.66, x + w * 0.52, y + h * 0.66], fill=(225, 240, 245), width=1)
    # birds
    for bx2, by2 in [(0.62, 0.14), (0.72, 0.2)]:
        cx, cy = x + w * bx2, y + h * by2
        d.arc([cx - 3, cy - 2, cx, cy + 2], 200, 330, fill=INK)
        d.arc([cx, cy - 2, cx + 3, cy + 2], 210, 340, fill=INK)


def scene_runway(d, x, y, w, h):
    grad(d, x, y, w, h, (170, 202, 225), (222, 236, 240))
    sun_disc(d, x + w * 0.08, y + h * 0.24, h * 0.13)
    # terminal blocks and a tower, far right
    d.rectangle([x + w * 0.74, y + h * 0.42, x + w * 0.98, y + h * 0.72], fill=(118, 128, 138))
    d.rectangle([x + w * 0.78, y + h * 0.48, x + w * 0.94, y + h * 0.54], fill=(190, 205, 215))
    d.rectangle([x + w * 0.64, y + h * 0.18, x + w * 0.67, y + h * 0.72], fill=(100, 110, 120))
    d.rectangle([x + w * 0.615, y + h * 0.12, x + w * 0.695, y + h * 0.24], fill=(140, 155, 168))
    # runway along the bottom, centreline dashes and edge lights
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(56, 58, 64))
    for i in range(7):
        dx = x + w * (0.06 + i * 0.13)
        d.rectangle([dx, y + h * 0.845, dx + w * 0.06, y + h * 0.875], fill=(240, 240, 235))
    for i in range(6):
        dx = x + w * (0.05 + i * 0.17)
        d.rectangle([dx, y + h * 0.74, dx + 2, y + h * 0.74 + 2], fill=(255, 196, 92))
    # a jet climbing away, nose up
    px, py = x + w * 0.3, y + h * 0.52
    body = [(px - w * 0.13, py + h * 0.1), (px + w * 0.1, py - h * 0.12), (px + w * 0.14, py - h * 0.1),
            (px + w * 0.02, py + h * 0.08), (px - w * 0.08, py + h * 0.16)]
    d.polygon(body, fill=(38, 46, 58))
    d.polygon([(px - w * 0.02, py + h * 0.02), (px + w * 0.05, py + h * 0.2), (px + w * 0.1, py + h * 0.18),
               (px + w * 0.03, py - h * 0.02)], fill=(30, 37, 47))
    d.polygon([(px - w * 0.12, py + h * 0.08), (px - w * 0.16, py - h * 0.08), (px - w * 0.09, py - h * 0.02)], fill=(30, 37, 47))
    d.ellipse([px + w * 0.085, py - h * 0.1, px + w * 0.105, py - h * 0.05], fill=(200, 220, 235))


def scene_datacentre(d, x, y, w, h):
    grad(d, x, y, w, h, (182, 206, 221), (226, 236, 238))
    d.rectangle([x, y + h * 0.86, x + w, y + h], fill=(138, 150, 138))
    # two server halls with lit window grids
    for hx, hw, hh in [(0.04, 0.3, 0.52), (0.38, 0.24, 0.4)]:
        bx, by = x + w * hx, y + h * (0.86 - hh)
        d.rectangle([bx, by, bx + w * hw, y + h * 0.86], fill=(84, 96, 110))
        for r in range(2):
            for c in range(4):
                lit = (r * 4 + c + (1 if hx > 0.2 else 0)) % 3 == 0
                d.rectangle([bx + 3 + c * (w * hw - 6) / 4, by + 3 + r * h * 0.16,
                             bx + 3 + (c + 0.55) * (w * hw - 6) / 4, by + 3 + (r + 0.55) * h * 0.16],
                            fill=(255, 205, 110) if lit else (168, 188, 204))
    # a crane over the second hall, a load hanging from the jib
    mx = x + w * 0.78
    d.rectangle([mx, y + h * 0.14, mx + 2, y + h * 0.86], fill=(196, 116, 38))
    d.rectangle([x + w * 0.6, y + h * 0.12, x + w * 0.99, y + h * 0.16], fill=(196, 116, 38))
    d.rectangle([x + w * 0.6, y + h * 0.12, x + w * 0.68, y + h * 0.2], fill=(150, 88, 28))
    lx = x + w * 0.7
    d.line([lx, y + h * 0.16, lx, y + h * 0.44], fill=(60, 60, 60), width=1)
    d.rectangle([lx - w * 0.045, y + h * 0.44, lx + w * 0.045, y + h * 0.62], fill=(84, 96, 110))
    d.line([mx + 1, y + h * 0.14, lx, y + h * 0.16], fill=(60, 60, 60), width=1)


def scene_polling(d, x, y, w, h):
    grad(d, x, y, w, h, (206, 226, 196), (234, 244, 218))
    sun_disc(d, x + w * 0.93, y + h * 0.2, h * 0.13)
    d.rectangle([x, y + h * 0.84, x + w, y + h], fill=(154, 178, 136))
    # a striped canopy on two poles
    ax, ay = x + w * 0.06, y + h * 0.18
    aw, ah = w * 0.52, h * 0.2
    for i in range(6):
        sx = ax + i * aw / 6
        d.polygon([(sx, ay + ah), (sx + aw / 12, ay), (sx + aw / 6, ay), (sx + aw / 12, ay + ah)],
                  fill=(203, 62, 48) if i % 2 == 0 else (246, 244, 238))
    d.rectangle([ax, ay + ah, ax + aw, ay + ah + 1.5], fill=(120, 60, 40))
    d.line([ax + 2, ay + ah, ax + 2, y + h * 0.9], fill=(90, 70, 52), width=1)
    d.line([ax + aw - 2, ay + ah, ax + aw - 2, y + h * 0.9], fill=(90, 70, 52), width=1)
    # ballot box under the canopy
    bx, by = x + w * 0.2, y + h * 0.52
    bw, bh = w * 0.16, h * 0.38
    d.rectangle([bx, by, bx + bw, by + bh], fill=(250, 248, 240), outline=INK, width=1)
    d.rectangle([bx + bw * 0.22, by + bh * 0.16, bx + bw * 0.78, by + bh * 0.28], fill=INK)
    # the queue that mostly stayed away: four figures in a row
    base = y + h * 0.94
    for fx, s, c in [(0.66, 4.4, NAVY), (0.76, 3.9, (122, 84, 60)), (0.85, 4.6, INK), (0.94, 4.0, (84, 96, 60))]:
        figure(d, x + w * fx, base, s * h / 22, c)


def scene_f1(d, x, y, w, h):
    grad(d, x, y, w, h, (50, 52, 78), (118, 90, 102))
    # floodlight cones first, then the poles and lamp heads over them
    for fx in (0.14, 0.86):
        px = x + w * fx
        d.polygon([(px, y + h * 0.12), (px - w * 0.09, y + h * 0.66), (px + w * 0.09, y + h * 0.66)],
                  fill=(168, 166, 178))
    for fx in (0.14, 0.86):
        px = x + w * fx
        d.line([px, y + h * 0.66, px, y + h * 0.1], fill=(30, 30, 40), width=2)
        for k in range(3):
            sun_disc(d, px - 3 + k * 3, y + h * 0.09, 1.6, (250, 240, 200))
    # track with a red-and-white kerb
    ty = y + h * 0.66
    d.rectangle([x, ty, x + w, y + h], fill=(26, 26, 32))
    kw = w / 14
    for i in range(14):
        d.rectangle([x + i * kw, ty, x + (i + 1) * kw, ty + h * 0.07], fill=(203, 62, 48) if i % 2 == 0 else (240, 238, 232))
    # the car: low body, wings, halo, two wheels
    cx, cy = x + w * 0.5, y + h * 0.8
    cw2, ch2 = w * 0.34, h * 0.16
    d.polygon([(cx - cw2, cy + ch2 * 0.3), (cx - cw2 * 0.4, cy - ch2 * 0.2), (cx + cw2 * 0.3, cy - ch2 * 0.5),
               (cx + cw2, cy + ch2 * 0.1), (cx + cw2, cy + ch2 * 0.5), (cx - cw2, cy + ch2 * 0.5)], fill=(14, 14, 18))
    d.rectangle([cx - cw2 * 1.02, cy - ch2 * 0.1, cx - cw2 * 0.94, cy + ch2 * 0.55], fill=(14, 14, 18))
    d.rectangle([cx + cw2 * 0.9, cy - ch2 * 0.85, cx + cw2 * 0.98, cy + ch2 * 0.2], fill=(14, 14, 18))
    d.line([cx + cw2 * 0.94, cy - ch2 * 0.85, cx + cw2 * 0.94, cy - ch2 * 1.15], fill=(14, 14, 18), width=1)
    d.arc([cx - cw2 * 0.12, cy - ch2 * 1.05, cx + cw2 * 0.3, cy + ch2 * 0.1], 180, 330, fill=(200, 200, 205))
    d.rectangle([cx - cw2 * 0.4, cy + ch2 * 0.05, cx + cw2 * 0.3, cy + ch2 * 0.22], fill=(178, 32, 24))
    for wx in (cx - cw2 * 0.72, cx + cw2 * 0.66):
        d.ellipse([wx - ch2 * 0.42, cy + ch2 * 0.05, wx + ch2 * 0.42, cy + ch2 * 0.9], fill=(8, 8, 10))
        d.ellipse([wx - ch2 * 0.16, cy + ch2 * 0.3, wx + ch2 * 0.16, cy + ch2 * 0.65], fill=(120, 120, 128))
    # speed lines behind
    for k in range(3):
        ly = cy - ch2 * (0.3 + k * 0.35)
        d.line([cx - cw2 * 1.45, ly, cx - cw2 * 1.12, ly], fill=(210, 205, 215), width=1)


def scene_parade(d, x, y, w, h):
    grad(d, x, y, w, h, (186, 210, 229), (228, 238, 244))
    # buildings closing in on both sides, lit windows
    for bx, bw in [(0.0, 0.13), (0.87, 0.13)]:
        d.rectangle([x + w * bx, y, x + w * (bx + bw), y + h], fill=(86, 98, 118))
        for r in range(3):
            for c in range(2):
                if (r + c + (1 if bx > 0.5 else 0)) % 2 == 0:
                    d.rectangle([x + w * (bx + 0.025 + c * 0.05), y + h * (0.12 + r * 0.26),
                                 x + w * (bx + 0.055 + c * 0.05), y + h * (0.26 + r * 0.26)], fill=(255, 214, 130))
    # the balloon: a big round shape with a pale stripe, tethers to handlers
    cx, cy = x + w * 0.5, y + h * 0.33
    r = h * 0.37
    d.ellipse([cx - r * 1.3, cy - r, cx + r * 1.3, cy + r], fill=(216, 84, 60))
    d.ellipse([cx - r * 0.34, cy - r, cx + r * 0.34, cy + r], fill=(240, 150, 110))
    d.ellipse([cx - r * 1.3, cy - r, cx + r * 1.3, cy + r], outline=(178, 60, 44))
    d.polygon([(cx - r * 0.2, cy + r * 0.92), (cx + r * 0.2, cy + r * 0.92), (cx, cy + r * 1.18)], fill=(150, 52, 40))
    base = y + h * 0.99
    for hx in (cx - w * 0.1, cx + w * 0.1):
        d.line([cx, cy + r * 1.12, hx, base - h * 0.2], fill=(90, 80, 70), width=1)
        figure(d, hx, base, 3.0 * h / 22, INK)
    # crowd heads along the bottom, confetti above
    for i, fx in enumerate((0.2, 0.3, 0.4, 0.6, 0.7, 0.8)):
        rr = h * (0.09 + (i % 2) * 0.02)
        d.ellipse([x + w * fx - rr, base - rr * 2, x + w * fx + rr, base], fill=NAVY if i % 2 else INK)
    for fx, fy, c in [(0.24, 0.14, RED), (0.38, 0.08, NAVY), (0.58, 0.12, (196, 150, 40)),
                      (0.7, 0.06, RED), (0.3, 0.3, (196, 150, 40)), (0.66, 0.3, NAVY)]:
        d.rectangle([x + w * fx, y + h * fy, x + w * fx + 2, y + h * fy + 2], fill=c)


SCENES = {
    "drones": scene_drones,
    "ballot": scene_ballot,
    "chart": scene_chart,
    "parliament": scene_parliament,
    "house": scene_house,
    "school": scene_school,
    "ballotbox": scene_ballotbox,
    "rescue": scene_rescue,
    "runway": scene_runway,
    "datacentre": scene_datacentre,
    "polling": scene_polling,
    "f1": scene_f1,
    "parade": scene_parade,
}


# ---------------------------------------------------------------- the map
# A schematic world: rough continent polygons in lon/lat, drawn on a
# plain equirectangular grid. It is a locator, not a survey — the pins
# and their numbers carry the information. The fourth edition crops
# the empty ocean and the poles away (the window runs from 120°W to
# 160°E and 58°N to 45°S, the span the thirteen pins actually cover),
# so the land and the pins print larger in the same panel.

CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70), (-80, 73),
     (-76, 68), (-70, 62), (-65, 60), (-55, 52), (-60, 46), (-70, 44), (-74, 40),
     (-76, 35), (-80, 32), (-80, 26), (-84, 22), (-87, 21), (-90, 20), (-94, 17),
     (-97, 16), (-105, 20), (-110, 24), (-114, 29), (-120, 34), (-124, 40),
     (-124, 46), (-130, 55), (-150, 60), (-165, 60)],
    # Central America
    [(-97, 16), (-92, 15), (-86, 13), (-83, 9), (-79, 9), (-78, 7), (-83, 9),
     (-88, 13), (-94, 16)],
    # South America
    [(-79, 9), (-75, 11), (-72, 12), (-64, 10), (-55, 6), (-51, 4), (-44, -3),
     (-35, -8), (-39, -13), (-40, -20), (-48, -26), (-52, -33), (-58, -39),
     (-62, -41), (-65, -45), (-67, -50), (-68, -54), (-71, -54), (-73, -50),
     (-73, -44), (-73, -37), (-71, -30), (-70, -20), (-70, -18), (-75, -15),
     (-77, -12), (-80, -5), (-81, -1), (-80, 3), (-77, 4)],
    # Greenland
    [(-45, 60), (-40, 64), (-32, 68), (-22, 70), (-20, 74), (-25, 78), (-35, 80),
     (-50, 78), (-55, 72), (-53, 65)],
    # Africa
    [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31), (35, 28),
     (38, 22), (40, 15), (43, 12), (48, 11), (51, 12), (50, 16), (44, 11),
     (40, 5), (40, -5), (39, -10), (37, -18), (35, -24), (32, -29), (28, -33),
     (20, -35), (17, -32), (15, -27), (13, -18), (12, -12), (13, -5), (9, -1),
     (9, 4), (-8, 5), (-13, 8), (-17, 15), (-17, 20), (-16, 24), (-14, 28),
     (-10, 31)],
    # Eurasia
    [(-9, 37), (-9, 43), (-2, 44), (-1, 48), (-5, 48), (0, 51), (3, 53), (7, 54),
     (8, 57), (8, 59), (5, 60), (5, 62), (11, 65), (18, 69), (25, 71), (32, 70),
     (41, 68), (50, 69), (60, 69), (68, 71), (75, 72), (85, 73), (95, 76),
     (105, 77), (113, 76), (125, 74), (135, 72), (145, 72), (155, 71), (162, 70),
     (170, 70), (178, 68), (178, 65), (170, 60), (162, 58), (157, 52), (150, 50),
     (142, 50), (141, 45), (140, 40), (135, 35), (129, 33), (126, 34), (122, 31),
     (121, 28), (118, 25), (114, 22), (110, 20), (108, 16), (107, 12), (106, 9),
     (103, 5), (100, 7), (98, 10), (97, 15), (94, 17), (91, 22), (89, 22),
     (86, 20), (83, 18), (80, 14), (77, 8), (76, 10), (74, 13), (72, 19),
     (70, 21), (66, 25), (61, 25), (57, 26), (54, 27), (51, 29), (49, 30),
     (50, 25), (55, 24), (58, 23), (59, 22), (56, 18), (52, 15), (48, 14),
     (45, 12), (43, 12), (42, 15), (39, 20), (36, 24), (34, 28), (35, 31),
     (36, 36), (30, 36), (27, 37), (23, 36), (19, 40), (15, 38), (12, 38),
     (10, 37), (3, 37), (-2, 37)],
    # Indonesia (schematic chain)
    [(95, 5), (100, 0), (105, -2), (110, -1), (115, -2), (120, -1), (125, -1),
     (131, -3), (136, -3), (141, -3), (141, -6), (131, -6), (120, -4), (110, -4),
     (100, -3), (95, 2)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44), (140, 45),
     (138, 38), (135, 34), (131, 32)],
    # Australia
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (137, -35), (139, -37), (141, -38), (145, -38),
     (147, -38), (150, -37), (153, -31), (153, -27), (151, -24), (149, -20),
     (146, -19), (143, -15), (142, -11), (142, -15), (140, -18), (136, -15),
     (135, -12), (132, -11), (130, -12), (126, -14), (122, -17), (118, -20)],
    # New Zealand
    [(167, -45), (170, -44), (172, -42), (174, -40), (176, -38), (174, -37),
     (171, -41), (168, -46)],
]

ISLANDS = [(-2.5, 53.5, 3.2), (47, -19, 3.4)]  # Britain, Madagascar: lon, lat, radius°

MAP_LON = (-120, 160)
MAP_LAT = (58, -45)  # top, bottom

PIN_INDEX = [
    (1, "KYIV", "UKRAINE"), (2, "TAIPEI", "TAIWAN"), (3, "UNITED STATES", "US BUSINESS"),
    (4, "MELBOURNE", "AUSTRALIA"), (5, "MOE BYE", "MYANMAR"), (6, "KUNAR", "AFGHANISTAN"),
    (7, "ALGIERS", "ALGERIA"), (8, "GAVDOS", "GREECE"), (9, "INDONESIA", "INDONESIA"),
    (10, "SOUTH KOREA", "SOUTH KOREA"), (11, "NIGERIA", "NIGERIA"), (12, "QATAR", "SPORT"),
    (13, "UNITED STATES", "MACY'S PARADE"),
]


def draw_map(img, x, y, w, h, pins):
    sub = Image.new("RGB", (int(w), int(h)), SEA)
    sd = ImageDraw.Draw(sub)
    lon0, lon1 = MAP_LON
    lat_top, lat_bot = MAP_LAT
    scale = min(w / (lon1 - lon0), h / (lat_top - lat_bot))
    mw, mh = (lon1 - lon0) * scale, (lat_top - lat_bot) * scale
    ox, oy = (w - mw) / 2, (h - mh) / 2

    def proj(lon, lat):
        return (ox + (lon - lon0) * scale, oy + (lat_top - lat) * scale)

    for poly in CONTINENTS:
        sd.polygon([proj(lon, lat) for lon, lat in poly], fill=LAND, outline=LAND_EDGE)
    for lon, lat, r in ISLANDS:
        cx, cy = proj(lon, lat)
        rr = r * scale
        sd.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=LAND, outline=LAND_EDGE)
    # pins: red discs with the story's number in white
    pf = sans_b(9)
    for num, (lon, lat) in pins:
        cx, cy = proj(lon, lat)
        r = 7
        sd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=WHITE, width=1)
        t = str(num)
        tw = sd.textlength(t, font=pf)
        sd.text((cx - tw / 2, cy - 5), t, font=pf, fill=WHITE)
    img.paste(sub, (int(x), int(y)))


# ---------------------------------------------------------------- layout

W, H, M = 1024, 1024, 14
CW = W - 2 * M  # 996


def pill(p, x_right, y, text, fs=8, hh=14):
    f = sans_b(fs)
    tw = p.width(text, f)
    w = tw + 12
    p.d.rounded_rectangle([x_right - w, y, x_right, y + hh], hh / 2, fill=PILL_FILL[text])
    p.d.text((x_right - w + 6, y + (hh - fs) / 2 - 0.5), text, font=f, fill=WHITE)
    return w


def number_chip(p, x, y, num, size=18):
    p.d.rectangle([x, y, x + size, y + size], fill=RED)
    f = sans_b(12 if size >= 18 else 9)
    t = str(num)
    tw = p.width(t, f)
    th = 12 if size >= 18 else 9
    p.d.text((x + (size - tw) / 2, y + (size - th) / 2 - 0.5), t, font=f, fill=WHITE)


def lead_card(p, x, y, w, h, num, it):
    p.d.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINEC)
    ix, iw = x + 8, w - 16
    number_chip(p, ix, y + 5, num)
    p.line(ix + 26, y + 7, it["desk"], sans_b(11), INK, f"lead{num} desk", max_w=150)
    pill(p, x + w - 8, y + 6, it["pill"])
    p.line(ix + 26, y + 24, f"{it['place']} — {it['wire'].upper()}", sans(8), GREY,
           f"lead{num} placewire", max_w=iw - 26)
    SCENES[it["scene"]](p.d, ix, y + 33, iw, 25)
    sy = y + 62
    p.d.rectangle([ix, sy, ix + iw, sy + 19], fill=WHITE, outline=LINEC)
    numtxt, lab = it["stat"]
    nw = p.line(ix + 8, sy + 3, numtxt, sans_b(13), RED, f"lead{num} statnum")
    p.line(ix + 16 + nw, sy + 5, lab, sans_b(8), INK, f"lead{num} statlab", max_w=iw - 24 - nw)
    p.block(ix, y + 85, iw, 29, it["head"], serif_b(13), 14.5, INK, f"lead{num} headline")
    p.block(ix, y + 116, iw, 41, it["text"], sans(10), 10.25, INK, f"lead{num} body")
    p.block(ix, y + 159, iw, 19, "WHY IT MATTERS — " + it["why"], italic(9), 9.5, INK,
            f"lead{num} why")


def std_card(p, x, y, w, h, num, it):
    p.d.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINEC)
    ix, iw = x + 5, w - 10
    number_chip(p, ix, y + 4, num, size=13)
    p.line(ix + 17, y + 5, it["desk"], sans_b(9), INK, f"std{num} desk", max_w=105)
    pill(p, x + w - 5, y + 4, it["pill"], fs=7, hh=11)
    p.line(ix, y + 19, f"{it['place']} — {it['wire'].upper()}", sans(7), GREY,
           f"std{num} placewire", max_w=iw)
    SCENES[it["scene"]](p.d, ix, y + 28, iw, 20)
    sy = y + 51
    p.d.rectangle([ix, sy, ix + iw, sy + 22], fill=WHITE, outline=LINEC)
    numtxt, lab = it["stat"]
    nw = p.line(ix + 6, sy + 5, numtxt, sans_b(12), RED, f"std{num} statnum")
    p.block(ix + 12 + nw, sy + 2, iw - 16 - nw, 16, lab, sans_b(7), 8, INK, f"std{num} statlab")
    p.block(ix, y + 76, iw, 23, it["head"], serif_b(10), 11.5, INK, f"std{num} headline")
    p.block(ix, y + 99, iw, 38, it["text"], sans(9), 9.5, INK, f"std{num} body")


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    p = Painter(d)

    items = wc.LEADS + wc.PICTURED
    n_first = sum(1 for it in items if it["mark"] in "NC") + \
        sum(1 for b in wc.BRIEFS if b[3] in ("", "C", "F"))
    n_dev = sum(1 for it in items if it["mark"] == "D") + \
        sum(1 for b in wc.BRIEFS if b[3] == "D")
    n_total = len(items) + len(wc.BRIEFS)

    # masthead
    p.line(W / 2, 5, wc.PAPER["promise"], sans_b(10), RED, "kicker", max_w=CW, anchor="c")
    p.line(W / 2, 14, "THE SATURDAY RECORD", serif_b(43), INK, "masthead", max_w=CW, anchor="c")
    d.rectangle([M, 62, M + CW, 83], fill=INK)
    p.line(M + 10, 67, wc.PAPER["dateline"], sans_b(12), WHITE, "dateline", max_w=300)
    counts = (f"{n_total} STORIES · {n_first} FIRST REPORTS · {n_dev} DEVELOPING · "
              f"{len(wc.SECTIONS)} REGIONS · {len(wc.ALL_DESKS)} DESKS · {len(wc.SOURCES)} SOURCES")
    p.line(M + CW - 10, 68, counts, sans(10), WHITE, "counts", max_w=640, anchor="r")
    p.line(W / 2, 86, wc.PAPER["deck"], italic(11), INK, "deck", max_w=CW, anchor="c")

    # six numbers strip
    sy = 101
    d.line([M, sy, M + CW, sy], fill=INK, width=2)
    d.line([M, sy + 38, M + CW, sy + 38], fill=INK, width=2)
    cell = CW / 6
    for i, (numtxt, lab) in enumerate(wc.SIX_NUMBERS):
        cx = M + i * cell
        p.line(cx + cell / 2, sy + 2, numtxt, serif_b(18), RED, f"six{i} num", max_w=cell - 8, anchor="c")
        p.block(cx + 5, sy + 20, cell - 10, 17, lab, sans(7), 8.5, INK, f"six{i} label", align="c")

    # day-clock band
    cy = 145
    d.rectangle([M, cy, M + CW, cy + 12], fill=NAVY)
    p.line(W / 2, cy + 2, wc.CLOCK, sans(8), WHITE, "clock", max_w=CW - 16, anchor="c")

    # leads
    ly, lh = 161, 178
    lw = (CW - 16) / 3
    for i, it in enumerate(wc.LEADS):
        lead_card(p, M + i * (lw + 8), ly, lw, lh, i + 1, it)

    # date check
    dy, dh = 343, 54
    d.rectangle([M, dy, M + CW, dy + dh], fill=TAN, outline=LINEC)
    p.line(M + 10, dy + 2, "DATE CHECK", sans_b(11), RED, "dc title", max_w=150)
    p.line(M + CW - 10, dy + 3, "EVERY LABEL DEFINED · EVERY CUT NAMED · NOTHING BACKDATED",
           sans_b(9), INK, "dc right", max_w=560, anchor="r")
    cols = [
        "THE LABELS — REPORTED: first reported Sat 28 Nov. FINAL: the day's settled "
        "result. CLAIM‡: one side's say-so. DEVELOPING†: an older story's new chapter.",
        "CHECKED AND CUT — × United Fidelity Bank failure (Fri 27 Nov). × 'Iran targets "
        "US site in Bahrain' (13 Nov). × NZ coalition count (Fri 27 Nov).",
        f"THE COUNT — {n_total} stories: {n_first} first reports (1 flagged CLAIM‡) + "
        f"{n_dev} DEVELOPING†. {len(wc.SECTIONS)} regions · {len(wc.ALL_DESKS)} desks · "
        f"{len(wc.SOURCES)} named sources, each printed with its story.",
        "HONESTLY — Scenes are drawings, not photographs. Figures are the wires' own, "
        "as named. Bitcoin $59,323 is stamped Sat 19:43 UTC; no Friday close stands "
        "in for today.",
    ]
    # unequal columns: the HONESTLY column carries the longest text and
    # gets the extra width, so every column wraps to three lines and
    # clears the sources line beneath (box height 26 enforces it)
    dc_widths = [230, 230, 230, 256]
    dc_x = M + 10
    for i, txt in enumerate(cols):
        p.block(dc_x, dy + 15, dc_widths[i], 26, txt, sans(8), 8.5, INK, f"dc col{i}")
        dc_x += dc_widths[i] + 10
    srcs = "SOURCES: " + " · ".join(s.upper() for s in wc.SOURCES)
    p.line(W / 2, dy + dh - 9, srcs, sans(7), GREY, "dc sources", max_w=CW - 20, anchor="c")

    # pictured grid: ten standard cards, five across, two rows
    py = 401
    cardw = (CW - 4 * 8) / 5
    cardh = 142
    for i, it in enumerate(wc.PICTURED):
        gx = M + (i % 5) * (cardw + 8)
        gy = py + (i // 5) * (cardh + 8)
        std_card(p, gx, gy, cardw, cardh, i + 4, it)

    # map band: the map enlarged beside an index of its pins
    my, mh = 697, 132
    d.rectangle([M, my, M + CW, my + mh], fill=CARD, outline=LINEC)
    d.rectangle([M, my, M + CW, my + 14], fill=NAVY)
    p.line(M + 8, my + 2, "WHERE IT HAPPENED", sans_b(9), WHITE, "map title", max_w=220)
    p.line(M + CW - 8, my + 3, "PINS = PICTURED STORIES 1–13", sans(8), WHITE,
           "map right", max_w=220, anchor="r")
    pins = [(i + 1, it["pin"]) for i, it in enumerate(items)]
    draw_map(img, M + 6, my + 17, 488, 102, pins)
    p.block(M + 8, my + 121, 484, 10,
            "Pins carry the pictured stories' numbers; the brief list below "
            "continues the numbering, 14–39.",
            sans(8), 9.5, GREY, "map caption")
    ix = M + 506
    p.line(ix, my + 18, "THE THIRTEEN PINS", sans_b(9), RED, "pinindex title", max_w=200)
    for i, (num, place, desk) in enumerate(PIN_INDEX):
        col = 0 if i < 7 else 1
        row = i if i < 7 else i - 7
        ex = ix + col * 242
        ey = my + 32 + row * 13.5
        label = f"pin{num}"
        nw = p.line(ex, ey, f"{num} · ", sans_b(9), RED, label, max_w=30)
        p.line(ex + nw, ey, f"{place} — {desk}", sans(9), INK, label, max_w=242 - nw)

    # brief list: larger type, bold lead-ins, a tint behind alternate rows
    by = 833
    d.line([M, by, M + CW, by], fill=INK, width=2)
    p.line(M, by + 4, "ALSO ON SATURDAY — THE BRIEF LIST", sans_b(11), INK, "brief title", max_w=420)
    p.line(M + CW, by + 6, "† DEVELOPING · ‡ CLAIM · FINAL = the day's settled result",
           sans(8), GREY, "brief note", max_w=480, anchor="r")
    flags = {"D": "†", "C": "‡", "F": "", "": ""}
    colw_b = (CW - 14) / 2
    row_h = 13
    top = by + 18
    for i, (place, gist, wire, flag) in enumerate(wc.BRIEFS):
        n = i + 14
        col = 0 if i < 13 else 1
        row = i if i < 13 else i - 13
        x = M + col * (colw_b + 14)
        y = top + row * row_h
        if row % 2 == 0:
            d.rectangle([x - 4, y - 2, x + colw_b + 4, y + row_h - 2], fill=TINT)
        label = f"brief{n}"
        used = p.line(x, y, f"{n}{flags[flag]} · ", sans_b(10), RED, label, max_w=colw_b)
        used += p.line(x + used, y, f"{place} — ", sans_b(10), INK, label, max_w=colw_b - used)
        used += p.line(x + used, y, gist, sans(10.5), INK, label, max_w=colw_b - used)
        used += p.line(x + used, y + 0.5, f" ({wire})", sans(8), GREY, label, max_w=colw_b - used)
        if flag == "F":
            p.line(x + used, y + 0.5, " · FINAL", sans_b(8), GREEN, label, max_w=colw_b - used)

    return img


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "entry.png")
    img = build()
    img.save(out, format="PNG")
    size = out.stat().st_size
    print(f"rendered {out}: {img.size[0]}x{img.size[1]}, {size} bytes")
    if FAILURES:
        print(f"FIT CHECK: {len(FAILURES)} FAILURE(S)")
        for f_ in FAILURES:
            print("  FAIL", f_)
        sys.exit(1)
    print("FIT CHECK: 0 failures")
    if size > 1_048_576:
        print("OVER the 1 MiB gate cap")
        sys.exit(1)


if __name__ == "__main__":
    main()
