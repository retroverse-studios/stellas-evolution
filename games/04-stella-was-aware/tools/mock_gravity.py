#!/usr/bin/env python3
"""The mock that decided #110: one room, four ways down.

Nothing here is a ROM. It is prototype 1's own sprite patterns, colours
and sky (src/arm/proto1.c), drawn with Pillow: the room as every game
has drawn it; with down at the left wall, the four turned with it; with
down at the right wall; and with down at the left wall and the shapes
kept upright, which is what #103 said before the author saw it. Under
them, the four as they are and as they are on a wall. The sky stays at
the top of the screen in every panel, as decided.

Square pixels, three times, like the manual pictures. On a television
the turned are longer and thinner than this shows.

    python3 tools/mock_gravity.py            writes art/gravity-mock.png

Needs Pillow.
"""
import os
import sys

from PIL import Image, ImageDraw

W, H, S = 160, 192, 3
STELLA, ALEX, MARCUS, FLICKER = range(4)
HEIGHT = [18, 6, 12, 8]
WIDTH = [8, 16, 8, 6]
COLOUR = [0x38, 0xCE, 0x84, 0x66]
EYES = [0xAF, 0xF5, 0xBF, 0xFD]            # held: two, facing left / right; then not held
FLICK_EYES = [0xAC, 0xD4, 0xBC, 0xF4]
FLICK_BODY, FLICK_RIM = 0xFC, 0x78
BANDS = [0x92, 0x94, 0x96, 0xA6, 0xA8, 0xB6, 0xB8, 0xD8, 0x28, 0x2A, 0x1A]
FLOOR = 176
WALL = 8

# the emulator's own rendering of those TIA colours (sampled from
# art/proto1-day.png)
RGB = {0x38: (213, 130, 74), 0xCE: (144, 252, 144), 0x84: (45, 50, 184), 0x66: (146, 70, 192),
       0x92: (24, 59, 157), 0x94: (45, 87, 176), 0x96: (66, 114, 194), 0xA6: (66, 136, 176),
       0xA8: (84, 160, 197), 0xB6: (66, 158, 130), 0xB8: (84, 184, 153), 0xD8: (135, 183, 84),
       0x28: (195, 144, 61), 0x2A: (210, 164, 74), 0x1A: (210, 210, 64),
       0x0A: (192, 192, 192), 0x06: (142, 142, 142), 0x0E: (236, 236, 236), 0x00: (0, 0, 0)}


class Screen:
    def __init__(self):
        self.px = [[0] * W for _ in range(H)]

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                if 0 <= xx < W and 0 <= yy < H:
                    self.px[yy][xx] = c

    def grid(self, g, x, y, c):
        """A character: 1 is body, 2 an eye."""
        for j, row in enumerate(g):
            for i, v in enumerate(row):
                if v:
                    self.px[y + j][x + i] = c if v == 1 else 0

    def mirror(self):
        self.px = [row[::-1] for row in self.px]

    def img(self):
        im = Image.new("RGB", (W, H))
        im.putdata([RGB[v] for row in self.px for v in row])
        return im.resize((W * S, H * S), Image.NEAREST)


def upright(c, held, face):
    """The character's pixels as prototype 1 draws them: 1 is body, 2 an
    eye, on the second double-line from the top, facing either way."""
    look = (0 if held else 2) + face
    g = []
    for line in range(HEIGHT[c]):
        row = line >> 1
        if c == FLICKER:
            p = FLICK_RIM if row in (0, 3) else (FLICK_EYES[look] if row == 1 else FLICK_BODY)
        else:
            p = EYES[look] if row == 1 else 0xFF
        out = []
        for b in range(8):
            on = (p >> (7 - b)) & 1
            if not on and p not in (0xFF, FLICK_BODY, FLICK_RIM):
                v = 2                       # a dark pixel of an eye row
            else:
                v = 1 if on else 0
            out += [v] * (2 if c == ALEX else 1)
        g.append(out)
    return g


def cw(g):
    """A quarter turn: the head, which was up, points right; the feet
    stand on a wall to the left."""
    h, w = len(g), len(g[0])
    return [[g[h - 1 - j][i] for j in range(h)] for i in range(w)]


def backdrop(s):
    for k, c in enumerate(BANDS):
        s.rect(0, 16 * k, W, 16, c)
    s.rect(18, 6, 44, 6, 0x0E)               # two clouds, as in the day frames
    s.rect(96, 24, 36, 6, 0x0E)


def slab(s, x, y, w, h, face):
    """Solid, the floor's greys: `face` is the side things stand on."""
    s.rect(x, y, w, h, 0x06)
    if face == "down":
        s.rect(x, y, w, 1, 0x0A)
    elif face == "left":
        s.rect(x + w - 1, y, 1, h, 0x0A)
    elif face == "right":
        s.rect(x, y, 1, h, 0x0A)


def frame(s):
    """The room's edges: a floor, and a wall at each end. In a sideways
    room one of the walls is the floor."""
    slab(s, 0, FLOOR, W, 192 - FLOOR, "down")
    slab(s, 0, 0, WALL, FLOOR, "left")
    slab(s, 160 - WALL, 0, WALL, FLOOR, "right")


def panel_down():
    s = Screen()
    backdrop(s)
    frame(s)
    slab(s, 56, 160, 48, 16, "down")         # a low step
    slab(s, 72, 128, 16, 32, "down")         # a column standing on it
    for c, x in ((STELLA, 20), (ALEX, 36), (MARCUS, 120), (FLICKER, 140)):
        s.grid(upright(c, c == STELLA, 1), x, FLOOR - HEIGHT[c], COLOUR[c])
    return s


def sideways(turned, right=False):
    """The same room with the floor on a wall: the step and the column
    are slabs sticking out of it. The sky stays where it always is."""
    s = Screen()
    backdrop(s)
    slab(s, 0, 0, WALL, FLOOR, "left")      # the wall that is the floor
    slab(s, 160 - WALL, 0, WALL, FLOOR, "right")
    slab(s, WALL, 72, 16, 48, "left")        # the step, on its side
    slab(s, 24, 88, 32, 16, "left")          # the column
    if turned:
        # standing on the wall: feet against it, head away from it
        s.grid(cw(upright(STELLA, True, 1)), WALL, 30, COLOUR[STELLA])
        s.grid(cw(upright(ALEX, False, 1)), WALL, 48, COLOUR[ALEX])
        s.grid(cw(upright(MARCUS, False, 0)), 24, 74, COLOUR[MARCUS])
        s.grid(cw(upright(FLICKER, False, 0)), 56, 90, COLOUR[FLICKER])
    else:
        # shapes kept (#103 as it was written): upright, their side to the wall
        s.grid(upright(STELLA, True, 0), WALL, 30, COLOUR[STELLA])
        s.grid(upright(ALEX, False, 0), WALL, 70, COLOUR[ALEX])
        s.grid(upright(MARCUS, False, 0), 24, 74, COLOUR[MARCUS])
        s.grid(upright(FLICKER, False, 0), 56, 90, COLOUR[FLICKER])
    if right:
        s.mirror()
    return s


def cast_row(kind, pixel=12, gap=3, pad=2):
    """The four side by side on one line, each pixel a square, to look at
    the shapes alone."""
    gs = []
    for c in (STELLA, ALEX, MARCUS, FLICKER):
        g = upright(c, c == STELLA, 1)
        if kind == "turned":
            g = cw(g)
        gs.append(g)
    h = max(len(g) for g in gs) + 2 * pad
    w = sum(len(g[0]) for g in gs) + gap * (len(gs) - 1) + 2 * pad
    im = Image.new("RGB", (w, h), (0, 0, 0))
    px = im.load()
    x = pad
    for c, g in zip((STELLA, ALEX, MARCUS, FLICKER), gs):
        for j, row in enumerate(g):
            for i, v in enumerate(row):
                if v:
                    px[x + i, h - pad - len(g) + j] = RGB[COLOUR[c]] if v == 1 else RGB[0x00]
        x += len(g[0]) + gap
    return im.resize((w * pixel, h * pixel), Image.NEAREST)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join("art", "gravity-mock.png")
    panels = [(panel_down(), "Down. The room as every game has drawn it."),
              (sideways(True), "Down at the left wall: the four turn with it."),
              (sideways(True, right=True), "Down at the right wall: the same, mirrored."),
              (sideways(False), "Down at the left wall, shapes kept upright: not kept.")]
    casts = [(cast_row("up"), "As they are: Stella, Alex, Marcus, Flicker."),
             (cast_row("turned"), "Turned, for a floor on the left.")]
    w, h, gap, cap = W * S, H * S, 10, 44
    sheet = Image.new("RGB", (4 * w + 5 * gap, h + cap + gap + max(c.height for c, _ in casts) + 4 * gap),
                      (20, 20, 24))
    d = ImageDraw.Draw(sheet)
    for i, (s, text) in enumerate(panels):
        sheet.paste(s.img(), (gap + i * (w + gap), gap))
        d.text((gap + i * (w + gap), gap + h + 14), text, fill=(236, 236, 236))
    y, x = gap + h + cap + gap, gap
    for im, text in casts:
        sheet.paste(im, (x, y))
        d.text((x, y + im.height + 10), text, fill=(236, 236, 236))
        x += im.width + 60
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    sheet.save(out, optimize=True)
    print("mock_gravity: " + out)


if __name__ == "__main__":
    main()
