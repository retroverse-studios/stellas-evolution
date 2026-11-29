#!/usr/bin/env python3
"""Check that every frame Game 1 makes is 262 lines, the length of a
television's.

tools/headless.py runs the cartridge through every screen, but its
console never counted a frame's lines. Decision #68 found what that
hid: the title ran 264 lines, the story screens 265 and play 263.

This check plays the story game through with the series' other
headless console (Game 3's tools/vcs.py, which counts lines and
cycles): the title, every story screen, all ten rooms, the world
turned over and all ten again, and the closing screen. In each room
it walks and jumps at random for a while, then stands every shape on
its light, as tools/headless.py does. Then RESET, SELECT for the
endless game, and 9,000 frames of that, its clock running out as
often as it will. It fails if any frame is not
262 lines, or any drawn line runs so long that a line is lost.

    python3 tools/check_frames.py ROM SYM [--frames N] [--seed N]
"""
import argparse
import collections
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "03-stellas-journey", "tools"))
import vcs  # noqa: E402

SCREEN = {0: "title", 1: "play", 2: "room done", 3: "closing", 4: "story"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("sym")
    ap.add_argument("--frames", type=int, default=24000)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    rom, sym = open(a.rom, "rb").read(), vcs.symbols(a.sym)
    r = vcs.Run(rom, sym)
    sym_vb = 47                                      # MainLoop's vertical blank timer
    rng = random.Random(a.seed)
    lines = collections.defaultdict(collections.Counter)
    bad, rooms, in_room, closings = [], set(), 0, 0
    stick, hold = "", 0
    endless_from = None
    for f in range(a.frames):
        state = r.r("State")
        fire = False
        if endless_from is None and closings > 6 and len(rooms) == 20:
            endless_from = f                         # then the endless game: RESET,
        if endless_from is not None:                 # SELECT on the title, and play
            g = f - endless_from                     # until its clock runs out, twice
            if g < 3 or (state == 0 and 20 <= g % 200 < 23):
                r.step_frame(reset=g < 3, select=g >= 3)
                n = r.lines[-1]
                if g >= 3:                           # (RESET starts the cartridge
                    lines["title"][n] += 1           # again mid-frame: those frames
                    if n != 262:                     # are short, as on any cartridge)
                        bad.append((f, "title, SELECT", n))
                continue
            name = "endless " + SCREEN.get(state, str(state))
            if state == 1:
                if hold == 0:
                    stick, hold = rng.choice(["", "L", "R", "L", "R", "D"]), rng.randrange(4, 30)
                hold -= 1
                r.step_frame(stick=stick, fire=rng.random() < 0.08)
            else:
                r.step_frame(fire=f % 40 < 3)
            n = r.lines[-1]
            lines[name][n] += 1
            if n != 262:
                bad.append((f, name, n))
            if g > 9000:
                break
            continue
        if state == 1:                               # play
            in_room += 1
            rooms.add((r.r("Quest") & 1, r.r("Level")))
            if hold == 0:
                stick, hold = rng.choice(["", "L", "R", "L", "R", "D"]), rng.randrange(4, 30)
            hold -= 1
            fire = rng.random() < 0.08
            if in_room > 90:                         # then onto the lights
                for i in range(r.r("CharCount")):
                    h = sym["STELLA_H"] if i == 0 else sym["ALEX_H"]
                    r.w("CharX", r.r("GoalX", i), i)
                    r.w("CharY", r.r("GoalY", i) + sym["GOAL_H"] - h, i)
                    for v in ("CharYLo", "CharVYHi", "CharVYLo"):
                        r.w(v, 0, i)
                    r.w("OnGround", 1, i)
                stick, fire = "", False
        else:
            in_room = 0
            stick = ""
            fire = f % 40 < 3                        # a press, then let go
            if state == 3 and f % 40 == 0:
                closings += 1
        r.step_frame(stick=stick, fire=fire)
        n = r.lines[-1]
        lines[SCREEN.get(state, state)][n] += 1
        if n != 262:
            bad.append((f, SCREEN.get(state, state), n))

    for name, c in lines.items():
        print(f"  {name:10} {sum(c.values()):6,} frames: " + ", ".join(f"{k} lines x {v}" for k, v in sorted(c.items())))
    vb = r.m.margins.get(sym_vb, [0])
    print(f"  rooms played: {len(rooms)} of 20 (ten, and ten with the world turned over)")
    print(f"  vertical blank: at worst {min(vb)} timer ticks spare")
    ok = not bad and len(rooms) == 20 and lines["closing"]
    if bad:
        other = [b for b in bad if b[1] != "closing"]
        print(f"FAIL: {len(bad)} frames not 262 lines, first {(other or bad)[:5]}")
    if len(rooms) != 20 or not lines["closing"]:
        print("FAIL: the walk did not reach every room and the closing screen")
    print("every frame 262 lines" if ok else "frame check FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
