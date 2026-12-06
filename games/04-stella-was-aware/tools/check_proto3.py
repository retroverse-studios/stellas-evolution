"""Prototype 3's checks (decisions #103, #110): a room whose down points
at a wall, the four turned with it, playing by Game 3's rules.

Runs build/proto3.bin in 6502.ts (tools/run.mjs) with the right
difficulty at A, so the stick is played at random, on each wall, and
compares every character the ARM says it drew with its turned shape,
pixel by pixel. Counts the frames a character waited for a sprite (a
third on the same lines as two others). Then checks the stick: along the
wall, away from it, and taking the next character.

    python3 tools/check_proto3.py build/proto3.bin build/proto3.sym
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROM, SYM = sys.argv[1], sys.argv[2]

NAMES = ["Stella", "Alex", "Marcus", "Flicker"]
TW = [8, 16, 8, 6]                  # the rules' width along the floor, px
TH = [9, 3, 6, 4]                   # and height along gravity, du
COLOUR = [0x38, 0xCE, 0x84, 0x66]
EYES = [0xAF, 0xF5, 0xBF, 0xFD]
FLICK_EYES = [0xAC, 0xD4, 0xBC, 0xF4]
FLICK_BODY, FLICK_RIM = 0xFC, 0x78
STELLA, ALEX, MARCUS, FLICKER = range(4)
LEFT, RIGHT = 2, 3                  # RULES_GRAV_LEFT, RULES_GRAV_RIGHT
ARM_BUDGET = 75000

labels = {}
for line in open(SYM):
    parts = line.split()
    if len(parts) >= 2 and parts[0].startswith("_"):
        labels[parts[0]] = int(parts[1], 16)
INFO = labels["_INFO"]

failures = 0


def check(ok, what):
    global failures
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        failures += 1


def run(frames, extra, dumps=()):
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "dump.json")
        cmd = ["node", os.path.join(HERE, "run.mjs"), ROM, "--frames", str(frames),
               "--dump", out, "--quiet"] + (["--dumps", ",".join(map(str, dumps))] if dumps else []) + extra
        res = subprocess.run(cmd, capture_output=True, text=True)
        return res, json.load(open(out))


def upright(c, row, held, face):
    look = (0 if c == held else 2) + face
    if c == FLICKER:
        if row in (0, 3):
            return FLICK_RIM
        return FLICK_EYES[look] if row == 1 else FLICK_BODY
    return EYES[look] if row == 1 else 0xFF


def turned(c, grav, held, face):
    """The turned picture: lines of columns, each column 2 px; 1 drawn."""
    h, w = TH[c], TW[c]
    lines = []
    for i in range(w):
        u = i if grav == LEFT else w - 1 - i
        b = u >> 1 if c == ALEX else u
        cols = []
        for k in range(h):
            row = h - 1 - k if grav == LEFT else k
            cols.append(upright(c, row, held, face) >> (7 - b) & 1)
        lines.append(cols)
    return lines


def frame_errors(frame, palette):
    ram, rows = frame["ram"], frame["rows"]
    info = ram[INFO:INFO + 32]
    grav, held = info[1], info[2]
    errors, waited = [], 0
    for c in range(4):
        sx, sy, face, drawn = info[8 + 4 * c:12 + 4 * c]
        if not drawn:
            waited += 1
            errors.append(0)
            continue
        colour = palette[COLOUR[c] >> 1]
        bad = 0
        for i, cols in enumerate(turned(c, grav, held, face)):
            for k, on in enumerate(cols):
                for dx in (0, 1):
                    x = sx + 2 * k + dx
                    if 0 <= x < 160 and (rows[sy + i][x] == colour) != bool(on):
                        bad += 1
        for line in (sy - 1, sy + TW[c]):       # nothing of it above or below
            if 0 <= line < 192:
                bad += sum(1 for k in range(2 * TH[c]) if 0 <= sx + k < 160 and rows[line][sx + k] == colour)
        errors.append(bad)
    return info, errors, waited


# ---- random play, on each wall
FRAMES = 1200
dumps = list(range(30, FRAMES, 6))
for wall, extra in (("left", []), ("right", ["--select", "2-8"])):
    res, data = run(FRAMES, ["--switch", "right_a,left_a"] + extra, dumps)
    tail = res.stdout.strip().splitlines()[-1] if res.stdout.strip() else res.stderr.strip()[-200:]
    check(res.returncode == 0, "the %s wall, played at random for %d frames: every frame 262 lines (%s)" % (wall, FRAMES, tail))
    palette = data["palette"]
    bad_frames = waits = late = resp = room = clouds = 0
    worst = [0] * 4
    first = None
    for f in data["frames"]:
        info, errors, waited = frame_errors(f, palette)
        waits += waited
        late += info[4]
        resp += info[5]
        room += info[3]
        clouds += info[30]
        if any(errors):
            bad_frames += 1
            first = first or (f["frame"], errors, info[8:24])
        worst = [max(a, b) for a, b in zip(worst, errors)]
    n = len(data["frames"])
    check(all(data["frames"][k]["ram"][INFO + 1] == (2 if wall == "left" else 3) for k in range(n)),
          "down at the %s wall all the while" % wall)
    check(bad_frames == 0, "every character drawn exactly, turned, in %d frames (wrong in %d; worst pixels %s)"
          % (n, bad_frames, dict(zip(NAMES, worst))))
    if first:
        print("     first: frame %d, wrong pixels %s, x/y/face/drawn %s" % first)
    print("     a character waited for a sprite: %d times in %d frames (%.1f%% of the four's frames)"
          % (waits, n, 100.0 * waits / (4 * n)))
    print("     late writes: %d; cloud lines left off: %d" % (late, clouds))
    check(resp == 0, "no sprite move missed its line")
    check(room == 0, "the room's playfield never missed a write (%d)" % room)

# ---- the ARM's time
res = subprocess.run(["node", os.path.join(HERE, "run.mjs"), ROM, "--frames", "600",
                      "--switch", "right_a", "--arm-count", "--quiet"], capture_output=True, text=True)
line = [l for l in res.stdout.splitlines() if l.startswith("ARM instructions")][0]
most = int(line.split("most ")[1].split(",")[0])
check(most <= ARM_BUDGET, "the ARM's busiest call: %d instructions, within %d" % (most, ARM_BUDGET))

# ---- the stick, on the left wall: down the screen is along the floor
res, a = run(80, [])
res, b = run(80, ["--hold", "down"])
ia, ib = a["ram"][INFO:INFO + 32], b["ram"][INFO:INFO + 32]
check(ib[9] > ia[9], "down walks Stella down the wall (line %d, %d without)" % (ib[9], ia[9]))
res, c = run(40, ["--tap", "fire@30-31"])
ic = c["ram"][INFO:INFO + 32]
check(ic[8] > ia[8] and not ic[31] & 1, "fire jumps Stella away from the wall (x %d, %d standing)" % (ic[8], ia[8]))
res, d = run(80, ["--hold", "left", "--tap", "fire@30-31"])
check(d["ram"][INFO + 2] == 1, "toward the wall with fire takes Alex")
res, d = run(80, ["--hold", "right", "--tap", "fire@30-31"])
check(d["ram"][INFO + 2] == 1, "away from the wall with fire takes Alex too")
res, d = run(80, ["--select", "20-30", "--hold", "left", "--tap", "fire@50-51"])
check(d["ram"][INFO + 2] == 1, "and on the right wall, either way across")
res, e = run(80, ["--select", "20-30", "--hold", "down"])
ie = e["ram"][INFO:INFO + 32]
check(ie[1] == 3 and ie[9] > ia[9], "on the right wall, down walks down the screen too (line %d)" % ie[9])

print("%d check%s failed" % (failures, "" if failures == 1 else "s") if failures else "all checks passed")
sys.exit(1 if failures else 0)
