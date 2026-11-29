#!/usr/bin/env python3
"""Check prototype 4's mechanic: two rooms, a gate and a switch, with
everything kept as it was left. (Prototype 1's, 2's and 3's checks run
on this ROM as well: see `make`.)

- THE GATE SHUT is a wall: walking into it stops at the edge. It is
  drawn steady, a grey column in the edge's four pixels, over the
  gate's three bands and nowhere else.
- A SWITCH HELD lights in its holder's colour and opens the gate, which
  blinks. Stepping off shuts it.
- THROUGH THE GATE: the walker comes in at the other room's far edge,
  alone in it. The other room is drawn, and nobody left behind is.
- BACK AGAIN: everyone left behind is exactly where they were, and the
  friend on the switch still holds it.
- ROOM 1'S SWITCH answers only to Flicker. Flicker holding it lets the
  last one through from room 0: the ending's rule, in miniature.
- A STACK WITH FLICKER IN IT goes through as one and keeps its shape.
- ABOVE THE GATE the edge is still a wall.
- LEFT ON A HEAD: whoever stood on the one who left falls, when its room
  is back.
- A SOAK across both rooms: every frame 262 lines, everyone drawn right
  or (in the other room) not at all, and everyone left behind found
  exactly where they were left.

    python3 tools/check_proto4.py ROM SYM [--quiet] [--frames N] [--seed N]
"""
import argparse
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import picture as P  # noqa: E402
import vcs  # noqa: E402
from check_proto1 import NAMES, Checks  # noqa: E402
from check_proto2 import Scene, off_base  # noqa: E402

STELLA, ALEX, MARCUS, FLICKER = range(4)
FLOOR = 248
SWITCH_A = 200                # room 0's switch: the centre ledge b25, x 64-96
SWITCH_B = 216                # room 1's: sw27, x 56-104, Flicker's
PARK_X = 200


class Rooms(Scene):
    def sc(self, name, i=0):
        return self.r.m.sc[(self.sym[name] & 0x7F) + i]

    def room(self):
        return self.sc("RoomW")

    def here(self):
        return self.sc("HereW")

    def picture(self, **kw):
        """Step a frame, as `step(look=True)` does, and keep its picture."""
        r = self.r
        self.drawn_x = [r.r("CharX", i) for i in range(4)]
        self.drawn_active = r.r("Active")
        self.here_drawn = self.here()
        srcs = []
        rows = P.render(P.frame(r, **kw), srcs)
        self.look(rows, srcs)
        lines, late = r.lines[-1], r.late[-1]
        if lines != 262 or late > 75:
            self.timing.append((r.frame, lines, late))
        return rows, srcs

    def band_row(self, band):
        """A picture row in the middle of a room band, at this view."""
        return 2 * (band * 8 + 3 - self.r.r("ViewY")) + 3


def ball(rows, srcs):
    """(the ball's x pixels, the rows it is on, its colours)."""
    xs, ys, cols = set(), set(), set()
    for y, (row, src) in enumerate(zip(rows, srcs)):
        for x, s_ in enumerate(src):
            if s_ == "BL":
                xs.add(x)
                ys.add(y)
                cols.add(row[x])
    return xs, ys, cols


def floor_scene(rom, sym, held, xs, on=None):
    """Everyone in xs on the floor at the given x; `on` = {who: (x, top)}
    for anyone standing somewhere else. The view on the floor."""
    s = Rooms(rom, sym, held, view=160)
    s.run(1)                                         # room 0 set up
    for ci, x in xs.items():
        s.place(ci, x, FLOOR)
    for ci, (x, top) in (on or {}).items():
        s.place(ci, x, top)
    s.start()
    s.run(8)                                         # every switch looked at
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("sym")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--frames", type=int, default=3000)
    ap.add_argument("--seed", type=int, default=4)
    a = ap.parse_args()
    rom, sym = open(a.rom, "rb").read(), vcs.symbols(a.sym)
    c = Checks(a.quiet)
    grey, off, sw_flick = sym["PFA_COLOR"], sym["LAMP_OFF"], sym["SW_FLICK"]

    print("the gate shut")
    s = floor_scene(rom, sym, STELLA, {STELLA: 100, ALEX: 8, MARCUS: 30, FLICKER: 50})
    s.run(60, stick="R")
    c.that("Stella walks right into the shut gate and stops at the edge, in room 0",
           s.x(STELLA) == 156 - s.width[STELLA] and s.room() == 0, f"x {s.x(STELLA)}, room {s.room()}")
    looks = [ball(*s.picture()) for _ in range(40)]
    gate_rows = set(range(2 * (224 - 160) + 1, 2 * (248 - 160) + 1))   # bands 28-30, view 160
    c.that("the shut gate is drawn steady: the edge's four pixels, every frame",
           all(xs == {156, 157, 158, 159} for xs, _, _ in looks), f"{[sorted(x) for x, _, _ in looks[:2]]}")
    c.that("over the gate's three bands and nowhere else, in grey",
           all(ys <= gate_rows and len(ys) == 48 and cols == {grey} for _, ys, cols in looks),
           f"rows {min(looks[0][1])}-{max(looks[0][1])}, colours {looks[0][2]}")
    c.that("drawn right", not s.bad, f"{s.bad[:2]}")

    print("a switch held")
    s = floor_scene(rom, sym, STELLA, {STELLA: 100, ALEX: 8, FLICKER: 50}, on={MARCUS: (76, SWITCH_A)})
    rows, srcs = s.picture()
    y = s.band_row(25)
    lit = {rows[y][x] for x in range(160) if srcs[y][x] == "PF"}
    c.that("Marcus on room 0's switch: it holds, and lights in his colour",
           s.sc("OnSwW") == 1 << MARCUS and lit == {s.col[MARCUS]}, f"OnSw {s.sc('OnSwW'):04b}, lit {lit}")
    shown = [bool(ball(*s.picture())[0]) for _ in range(64)]
    c.that("the open gate blinks", any(shown) and not all(shown), f"shown {sum(shown)} of 64")
    s.r.w("Active", MARCUS)
    s.run(40, stick="R")
    rows, srcs = s.picture()
    lit = {rows[y][x] for x in range(160) if srcs[y][x] == "PF"}
    shown = [bool(ball(*s.picture())[0]) for _ in range(40)]
    c.that("Marcus walks off: the switch goes dark and the gate shuts",
           s.sc("OnSwW") == 0 and lit == {off} and all(shown), f"OnSw {s.sc('OnSwW')}, lit {lit}")

    print("through the gate")
    s = floor_scene(rom, sym, STELLA, {STELLA: 120, ALEX: 8, FLICKER: 50}, on={MARCUS: (76, SWITCH_A)})
    left = {ci: (s.x(ci), s.y(ci)) for ci in range(4)}
    for f in range(60):
        s.step(stick="R", look=True)
        if s.room() == 1:
            break
    c.that("Stella walks into the open gate and comes into room 1 at its left edge",
           s.room() == 1 and s.x(STELLA) == 4 and s.y(STELLA) == left[STELLA][1],
           f"room {s.room()}, x {s.x(STELLA)}, y {s.y(STELLA)}")
    c.that("alone in it: everyone else waits off the edge",
           s.here() == 1 << STELLA and all(s.x(ci) == PARK_X for ci in (ALEX, MARCUS, FLICKER)),
           f"Here {s.here():04b}, x {[s.x(i) for i in range(4)]}")
    rows, srcs = s.picture()
    y = s.band_row(27)
    pf = {x for x in range(160) if srcs[y][x] == "PF"}
    c.that("room 1 is drawn: its switch ledge, 56 to 104", pf == set(range(56, 104)), f"{sorted(pf)[:3]}...")
    seen = {sym_ for row in srcs for sym_ in row if sym_ in (0, 1)}
    c.that("and only Stella is: P0, nobody on P1", seen <= {0} and not s.bad, f"{seen}, {s.bad[:2]}")
    looks = [ball(*s.picture()) for _ in range(64)]
    xs = set().union(*(x for x, _, _ in looks))
    c.that("room 1's gate is at its left edge, blinking: Marcus still holds the switch in room 0",
           xs == {0, 1, 2, 3} and any(x for x, _, _ in looks) and not all(x for x, _, _ in looks),
           f"x {sorted(xs)}, shown {sum(bool(x) for x, _, _ in looks)} of 64")
    s.run(30, stick="R")

    print("back again")
    for f in range(80):
        s.step(stick="L", look=True)
        if s.room() == 0:
            break
    c.that("Stella walks back through and comes into room 0 at its right edge",
           s.room() == 0 and s.x(STELLA) == 156 - s.width[STELLA], f"room {s.room()}, x {s.x(STELLA)}")
    s.run(8)
    c.that("everyone left behind is exactly where they were",
           all((s.x(ci), s.y(ci)) == left[ci] for ci in (ALEX, MARCUS, FLICKER)) and s.here() == 15,
           f"{[(s.x(i), s.y(i)) for i in range(4)]} vs {left}")
    c.that("and Marcus still holds the switch", s.sc("OnSwW") == 1 << MARCUS, f"OnSw {s.sc('OnSwW'):04b}")
    c.that("drawn right all the way", not s.bad and not s.timing, f"{s.bad[:2]} {s.timing[:2]}")

    print("room 1's switch")
    s = floor_scene(rom, sym, FLICKER, {FLICKER: 132, STELLA: 100, ALEX: 8}, on={MARCUS: (76, SWITCH_A)})
    s.run(40, stick="R")
    c.that("Flicker goes through", s.room() == 1 and s.here() == 1 << FLICKER, f"room {s.room()}")
    s.step(stick="D", fire=True)                      # the next one: Stella, in room 0
    s.run(2)
    c.that("down and fire takes the next one, Stella, and the view goes to her room",
           s.r.r("Active") == STELLA and s.room() == 0 and s.here() == 0b0111,
           f"Active {s.r.r('Active')}, room {s.room()}, Here {s.here():04b}")
    s.run(60, stick="R")
    c.that("and Stella follows Flicker through", s.room() == 1 and s.here() == (1 << FLICKER | 1 << STELLA),
           f"room {s.room()}, Here {s.here():04b}")
    s.place(STELLA, 76, SWITCH_B)
    s.run(8)
    rows, srcs = s.picture()
    y = s.band_row(27)
    lit = {rows[y][x] for x in range(160) if srcs[y][x] == "PF"}
    c.that("Stella on room 1's switch: it doesn't hold, and stays Flicker's dark hue",
           not s.sc("OnSwW") >> STELLA & 1 and lit == {sw_flick}, f"OnSw {s.sc('OnSwW'):04b}, lit {lit}")
    s.place(STELLA, 20, FLOOR)
    s.place(FLICKER, 76, SWITCH_B)
    s.run(8)
    rows, srcs = s.picture()
    lit = {rows[y][x] for x in range(160) if srcs[y][x] == "PF"}
    c.that("Flicker on it: it holds, in Flicker's colour",
           s.sc("OnSwW") >> FLICKER & 1 and lit == {s.col[FLICKER]}, f"OnSw {s.sc('OnSwW'):04b}, lit {lit}")
    s.r.w("Active", STELLA)
    for _ in range(3):                                # Stella to Marcus, in room 0
        s.step(stick="D", fire=True)
        s.run(2)
        if s.r.r("Active") == MARCUS:
            break
    c.that("down and fire to Marcus: the view goes back to room 0",
           s.r.r("Active") == MARCUS and s.room() == 0, f"Active {s.r.r('Active')}, room {s.room()}")
    s.run(40, stick="L")                              # off the switch, down to the floor
    c.that("Marcus steps off room 0's switch, and the gate stays open: Flicker holds it from room 1",
           s.sc("OnSwW") == 1 << FLICKER, f"OnSw {s.sc('OnSwW'):04b}, Marcus x {s.x(MARCUS)} y {s.y(MARCUS)}")
    s.run(150, stick="R")
    c.that("so the last one walks out: Marcus is in room 1 with Flicker and Stella",
           s.room() == 1 and s.here() == (1 << FLICKER | 1 << MARCUS | 1 << STELLA)
           and not s.bad and not s.timing,
           f"room {s.room()}, Here {s.here():04b}, {s.bad[:1]} {s.timing[:1]}")

    print("a stack with Flicker in it")
    s = floor_scene(rom, sym, FLICKER, {FLICKER: 120, ALEX: 8}, on={MARCUS: (76, SWITCH_A)})
    s.on_head(STELLA, FLICKER, -1)
    s.run(3)
    for f in range(80):
        s.step(stick="R", look=True)
        if s.room() == 1:
            break
    s.run(4)
    c.that("Flicker carrying Stella goes through as one",
           s.room() == 1 and s.here() == (1 << FLICKER | 1 << STELLA)
           and s.r.r("Fused") == (1 << FLICKER | 1 << STELLA), f"room {s.room()}, Fused {s.r.r('Fused'):04b}")
    c.that("and keeps its shape: Stella one pixel left of Flicker, on its head, the left one at the edge",
           s.x(STELLA) == s.x(FLICKER) - 1 == 4 and s.r.r("OnHead", STELLA) == FLICKER and not off_base(s),
           f"Stella x {s.x(STELLA)}, Flicker x {s.x(FLICKER)}, {off_base(s)}")
    c.that("drawn right all the way", not s.bad and not s.timing, f"{s.bad[:2]} {s.timing[:2]}")

    s = floor_scene(rom, sym, FLICKER, {FLICKER: 124}, on={MARCUS: (76, SWITCH_A)})
    s.on_head(STELLA, FLICKER, -1)
    s.on_head(ALEX, STELLA, -4)
    s.run(3)
    os_t = sym["OS_TIM"]
    for f in range(80):
        n0 = len(s.r.m.margins.get(os_t, []))
        s.step(stick="R", look=True)
        if s.room() == 1:
            break
    left = s.r.m.margins.get(os_t, [])[n0:]
    s.run(4)
    c.that("a tower of three on Flicker goes through as one, in a frame of 262 lines",
           s.room() == 1 and s.r.r("Fused") == 0b1011 and not off_base(s) and not s.timing and not s.bad,
           f"room {s.room()}, Fused {s.r.r('Fused'):04b}, {off_base(s)}, {s.timing[:2]}, {s.bad[:1]}")
    print(f"  (overscan when the tower went through: {left} ticks spare)")

    print("above the gate")
    s = floor_scene(rom, sym, STELLA, {ALEX: 8, FLICKER: 50},
                    on={MARCUS: (76, SWITCH_A), STELLA: (130, 216)})   # b27r, 120-152
    s.run(40, stick="R")
    c.that("Stella on the ledge above the open gate walks to the edge and stays in room 0",
           s.room() == 0 and s.x(STELLA) == 156 - s.width[STELLA] and s.standing_on(STELLA, 216),
           f"room {s.room()}, x {s.x(STELLA)}, y {s.y(STELLA)}")

    print("left on a head")
    s = floor_scene(rom, sym, ALEX, {ALEX: 140, FLICKER: 50}, on={MARCUS: (76, SWITCH_A)})
    s.on_head(STELLA, ALEX, 4)
    s.run(3)
    s.run(4, stick="R")
    c.that("Alex, at the edge with Stella on his head, goes through; Stella stays",
           s.room() == 1 and s.here() == 1 << ALEX, f"room {s.room()}, Here {s.here():04b}")
    s.run(40, stick="L")
    s.run(30)
    c.that("back in room 0, Stella has fallen to the floor where she stood",
           s.room() == 0 and s.standing_on(STELLA, FLOOR) and s.x(STELLA) == 144,
           f"room {s.room()}, Stella x {s.x(STELLA)} y {s.y(STELLA)}")

    print(f"a soak across both rooms, {a.frames:,} frames")
    rng = random.Random(a.seed)
    s = floor_scene(rom, sym, STELLA, {STELLA: 100, ALEX: 8, FLICKER: 50}, on={MARCUS: (76, SWITCH_A)})
    moved_away, changes, stick, hold = [], 0, "", 0
    os_t = sym["OS_TIM"]
    os_left = []
    for f in range(a.frames):
        if f % 400 == 0 and f:                       # a new crowd in this room
            here = [ci for ci in range(4) if s.here() >> ci & 1]
            xs = sorted(rng.sample(range(8, 132, 12), len(here)))
            for ci, x in zip(rng.sample(here, len(here)), xs):
                s.place(ci, x, FLOOR)
            holder = [ci for ci in here if s.room() == 0 or ci == FLICKER]
            if holder and rng.random() < 0.8:
                s.place(rng.choice(holder), 76, SWITCH_A if s.room() == 0 else SWITCH_B)
        if hold == 0:
            stick = rng.choice(["", "L", "R", "L", "R", "R", "D"])
            hold = rng.randrange(8, 60)
        hold -= 1
        fire = rng.random() < 0.04
        room0, here0 = s.room(), s.here()
        pos0 = [(s.x(ci), s.y(ci)) for ci in range(4)]
        n0 = len(s.r.m.margins.get(os_t, []))
        t0 = len(s.timing)
        s.step(look=(f % 10 == 0), stick=stick, fire=fire)
        if f % 400 in (0, 1, 2) and f:
            del s.timing[t0:]                        # the harness's placements
            continue
        os_left += s.r.m.margins.get(os_t, [])[n0:]
        if s.room() != room0:
            changes += 1
            for ci in range(4):
                if here0 >> ci & 1 and not s.here() >> ci & 1:
                    s.left_at = getattr(s, "left_at", {})
                    s.left_at[ci] = pos0[ci]         # left behind
                elif not here0 >> ci & 1 and s.here() >> ci & 1:
                    was = getattr(s, "left_at", {}).get(ci)
                    if was is not None and (s.x(ci), s.y(ci)) != was:
                        moved_away.append((s.r.frame, NAMES[ci], was, (s.x(ci), s.y(ci))))
        else:
            for ci in range(4):
                if not s.here() >> ci & 1 and (s.x(ci), s.y(ci)) != pos0[ci]:
                    moved_away.append((s.r.frame, NAMES[ci], "moved while away", pos0[ci]))
    c.that(f"the soak changes room ({changes} times)", changes >= 6, f"{changes}")
    c.that("every frame 262 lines, no drawn line late", not s.timing, f"{len(s.timing)} bad, first {s.timing[:3]}")
    c.that("everyone drawn whole, or in the other room not at all", not s.bad, f"{s.bad[:2]}")
    c.that("everyone left behind is found where they were left, and nobody away moves",
           not moved_away, f"{len(moved_away)}, first {moved_away[:3]}")
    c.that("the stack stays clear of the variables",
           s.r.m.min_sp + 1 > sym["RamEnd"] and not s.r.m.tia_hits and not s.r.m.sc_bad_reads,
           f"lowest push ${s.r.m.min_sp + 1:02X}")
    vs = s.r.m.margins.get(sym["VS_TIM"], [])
    print(f"  (VSYNC: at worst {min(vs)} ticks of 8 spare; vertical blank: at worst"
          f" {min(s.r.m.margins[sym['VB_TIM']])} of 64; overscan: at worst {min(os_left)})")

    print(f"\n{c.n - len(c.fails)} of {c.n} checks pass")
    sys.exit(1 if c.fails else 0)


if __name__ == "__main__":
    main()
