#!/usr/bin/env python3
"""Check prototype 3's mechanic: bodies that block. (Prototype 1's and
2's checks run on this ROM as well: see `make`.)

- WALKING INTO A FRIEND stops at the friend's edge, from either side,
  at either speed, and the friend doesn't move. Nobody pushes.
- WALKING AWAY is never blocked.
- TWO WHO OVERLAP (one jumped up past the other) can walk apart.
- ON A HEAD is not beside: a rider walks off a friend's head, and
  Stella still jumps up past a friend and lands on its head.
- A STACK WITH FLICKER IN IT stops as one when any member reaches a
  friend outside it, and its own members never block it.
- A SOAK OF CROWDS: all four on the floor, random walking, jumping and
  changing who is held. Every frame 262 lines, and no walk ever takes
  one character into another: a new overlap only ever comes from a
  jump up past someone.

    python3 tools/check_proto3.py ROM SYM [--quiet]
"""
import argparse
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vcs  # noqa: E402
from check_proto1 import NAMES, Checks  # noqa: E402
from check_proto2 import Scene, off_base  # noqa: E402

STELLA, ALEX, MARCUS, FLICKER = range(4)
FLOOR = 248                       # the room's floor: the bottom box's top


def overlap(s, a, b):
    """Strict overlap of two characters' boxes, as the game tests it."""
    ax, ay, bx, by = s.x(a), s.y(a), s.x(b), s.y(b)
    return (ax < bx + s.width[b] and bx < ax + s.width[a]
            and ay < by + s.height[b] and by < ay + s.height[a])


def floor_scene(rom, sym, held, xs):
    """Everyone in xs on the floor at the given x; the rest far up the
    room. The view on the floor."""
    s = Scene(rom, sym, held, view=160)
    for ci, x in xs.items():
        s.place(ci, x, FLOOR)
    for ci in set(range(4)) - set(xs):
        s.place(ci, 20 + 30 * ci, 104)               # the rung over the static
    s.start()
    s.run(3)
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("sym")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--frames", type=int, default=2400)
    ap.add_argument("--seed", type=int, default=11)
    a = ap.parse_args()
    rom, sym = open(a.rom, "rb").read(), vcs.symbols(a.sym)
    c = Checks(a.quiet)

    print("walking into a friend")
    s = floor_scene(rom, sym, STELLA, {STELLA: 40, MARCUS: 70})
    s.run(40, stick="R", look=True)
    c.that("Stella walks right into Marcus and stops at his edge",
           s.x(STELLA) == 70 - s.width[STELLA], f"Stella x {s.x(STELLA)}, Marcus x {s.x(MARCUS)}")
    c.that("Marcus doesn't move: nobody pushes", s.x(MARCUS) == 70, f"Marcus x {s.x(MARCUS)}")
    c.that("both drawn right", not s.bad, f"{s.bad[:2]}")
    s.run(10, stick="L")
    c.that("walking away is never blocked", s.x(STELLA) == 70 - s.width[STELLA] - 10,
           f"Stella x {s.x(STELLA)}")

    s = floor_scene(rom, sym, ALEX, {ALEX: 100, MARCUS: 61})
    s.run(30, stick="L")
    c.that("Alex, two pixels a frame, walks left into Marcus and stops exactly at his edge",
           s.x(ALEX) == 61 + s.width[MARCUS] and s.x(MARCUS) == 61,
           f"Alex x {s.x(ALEX)}, Marcus x {s.x(MARCUS)}")

    s = floor_scene(rom, sym, FLICKER, {FLICKER: 30, STELLA: 80})
    s.run(80, stick="R")
    c.that("Flicker is solid sideways too", s.x(FLICKER) == 80 - s.width[FLICKER],
           f"Flicker x {s.x(FLICKER)}")

    print("two who overlap")
    s = floor_scene(rom, sym, STELLA, {STELLA: 40, MARCUS: 44})
    s.run(10, stick="L")
    c.that("Stella, placed overlapping Marcus, walks out of him", s.x(STELLA) == 30,
           f"Stella x {s.x(STELLA)}")

    print("on a head is not beside")
    s = floor_scene(rom, sym, ALEX, {STELLA: 40})
    s.on_head(ALEX, STELLA, -4)
    s.run(3)
    s.run(30, stick="R")
    c.that("Alex walks off Stella's head and falls to the floor beside her",
           s.x(ALEX) > 40 + s.width[STELLA] and s.standing_on(ALEX, FLOOR),
           f"Alex x {s.x(ALEX)} y {s.y(ALEX)}")

    s = floor_scene(rom, sym, STELLA, {STELLA: 40, MARCUS: 42})
    s.jump(look=True)
    s.run(50, look=True)
    c.that("Stella jumps up past Marcus and lands on his head",
           s.r.r("OnHead", STELLA) == MARCUS and s.standing_on(STELLA, FLOOR - s.height[MARCUS]),
           f"on {s.r.r('OnHead', STELLA)}, y {s.y(STELLA)}")
    c.that("drawn right all the way", not s.bad, f"{s.bad[:2]}")

    print("a stack with Flicker in it")
    s = floor_scene(rom, sym, FLICKER, {FLICKER: 40, MARCUS: 72})
    s.on_head(STELLA, FLICKER, -1)
    s.run(3)
    x0 = s.x(STELLA), s.x(FLICKER)
    s.run(40, stick="R", look=True)
    moved = s.x(STELLA) - x0[0], s.x(FLICKER) - x0[1]
    c.that("Flicker carrying Stella walks into Marcus: Stella, the wider, stops at his edge",
           moved[0] == moved[1] > 0 and s.x(STELLA) + s.width[STELLA] == 72,
           f"moved {moved}, Stella x {s.x(STELLA)}, Marcus x {s.x(MARCUS)}")
    c.that("and the stack is still one", s.r.r("Fused") == (1 << STELLA | 1 << FLICKER),
           f"Fused {s.r.r('Fused'):04b}")
    c.that("drawn right all the way", not s.bad, f"{s.bad[:2]}")

    s = floor_scene(rom, sym, MARCUS, {MARCUS: 40, ALEX: 100})
    s.on_head(FLICKER, MARCUS, 1)
    s.run(3)
    s.run(60, stick="R")
    c.that("Marcus carrying Flicker walks into Alex and stops at his edge",
           s.x(MARCUS) + s.width[MARCUS] == 100 and s.x(FLICKER) == s.x(MARCUS) + 1,
           f"Marcus x {s.x(MARCUS)}, Flicker x {s.x(FLICKER)}, Alex x {s.x(ALEX)}")

    s = floor_scene(rom, sym, FLICKER, {FLICKER: 40})
    s.on_head(STELLA, FLICKER, -1)
    s.on_head(MARCUS, STELLA, 0)
    s.on_head(ALEX, MARCUS, -4)
    s.run(3)
    x0 = s.x(FLICKER)
    s.run(20, stick="R")
    c.that("all four in one stack: nobody is outside it, and it walks",
           s.r.r("Fused") == 15 and s.x(FLICKER) > x0, f"Fused {s.r.r('Fused'):04b}, moved {s.x(FLICKER) - x0}")

    print(f"a soak of crowds: all four on the floor, {a.frames:,} frames")
    rng = random.Random(a.seed)
    s = floor_scene(rom, sym, STELLA, {STELLA: 20, ALEX: 50, MARCUS: 90, FLICKER: 120})
    walked_in, misaligned, stick, hold = [], [], "", 0
    os_t = sym["OS_TIM"]
    os_left = []
    for f in range(a.frames):
        if f % 300 == 0 and f:                       # a new crowd, spaced apart
            xs = sorted(rng.sample(range(4, 140, 12), 4))
            for ci, x in zip(rng.sample(range(4), 4), xs):
                s.place(ci, x, FLOOR)
        if hold == 0:
            stick = rng.choice(["", "L", "R", "L", "R", "D"])
            hold = rng.randrange(4, 30)
        hold -= 1
        fire = rng.random() < 0.06
        before = {(i, j): overlap(s, i, j) for i in range(4) for j in range(i + 1, 4)}
        y0 = [s.y(i) for i in range(4)]
        back0 = s.r.r("BackN")
        n0 = len(s.r.m.margins.get(os_t, []))
        t0 = len(s.timing)
        s.step(look=(f % 20 == 0), stick=stick, fire=fire)
        if f % 300 in (0, 1, 2) and f:
            # Four characters dropped at once land together, which play
            # can't arrange, and those nobody holds land a frame later
            # (decision #64): the harness's frames, not the game's.
            del s.timing[t0:]
            continue
        os_left += s.r.m.margins.get(os_t, [])[n0:]
        misaligned += off_base(s)
        if s.r.r("BackN") != back0:
            continue                                 # sent back to a lamp: may land on anyone
        for (i, j), was in before.items():
            rose = s.y(i) < y0[i] or s.y(j) < y0[j]
            if not was and overlap(s, i, j) and not rose:
                walked_in.append((f, NAMES[i], NAMES[j], s.x(i), s.x(j)))
    c.that("every frame 262 lines, no drawn line late", not s.timing,
           f"{len(s.timing)} bad, first {s.timing[:3]}")
    c.that("no walk takes anyone into anyone", not walked_in, f"{len(walked_in)}, first {walked_in[:3]}")
    c.that("every character drawn whole or not at all", not s.bad, f"{s.bad[:2]}")
    c.that("everyone in Flicker's stack sits exactly on the one below", not misaligned,
           f"{len(misaligned)}, first {misaligned[:3]}")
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
