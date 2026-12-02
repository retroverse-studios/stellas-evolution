"""Prototype 1's checks (decision #105): every character drawn exactly,
every frame, in its own colour, with its eyes.

Runs build/proto1.bin in 6502.ts (tools/run.mjs) with the right
difficulty at A, so everyone shuffles at random, and compares each
character's pixels in many frames with what the ARM says it drew
(the display data's _INFO). Then checks the stick, fire and SELECT.

    python3 tools/check_proto1.py build/proto1.bin build/proto1.sym
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROM, SYM = sys.argv[1], sys.argv[2]

NAMES = ["Stella", "Alex", "Marcus", "Flicker"]
HEIGHT = [18, 6, 12, 8]
COLOUR = [0x38, 0xCE, 0x84, 0x66]
EYES = [0xAF, 0xF5, 0xBF, 0xFD]
FLICK_EYES = [0xAC, 0xD4, 0xBC, 0xF4]
FLICK_BODY, FLICK_RIM = 0xFC, 0x78
STELLA, ALEX, MARCUS, FLICKER = range(4)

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


def run(frames, extra, dumps):
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "dump.json")
        cmd = ["node", os.path.join(HERE, "run.mjs"), ROM, "--frames", str(frames),
               "--dump", out, "--dumps", ",".join(map(str, dumps)), "--quiet"] + extra
        res = subprocess.run(cmd, capture_output=True, text=True)
        return res, json.load(open(out))


def picture(c, row, held, face):
    look = (0 if c == held else 2) + face
    if c == FLICKER:
        if row in (0, 3):
            return FLICK_RIM
        return FLICK_EYES[look] if row == 1 else FLICK_BODY
    return EYES[look] if row == 1 else 0xFF


def drawn_bits(c, row, held, face, eyes_open):
    """The 8 bits the character shows on a row; missile rows are solid."""
    if c in (STELLA, MARCUS) and not (row == 1 and eyes_open):
        return 0xFF
    return picture(c, row, held, face)


WIDTH = [8, 16, 8, 6]


def frame_errors(frame, palette, seams=None):
    """Pixels wrong for each character, in one frame. Where two characters
    touch, a colour change can land only on every third pixel: up to 2
    pixels a line at the join may take the neighbour's colour. Those are
    counted in seams[0], not as errors (decision #107)."""
    ram, rows = frame["ram"], frame["rows"]
    info = ram[INFO:INFO + 32]
    held = info[2]
    box = [info[8 + 4 * c:10 + 4 * c] for c in range(4)]
    errors = []
    for c in range(4):
        x, y, face, eyes_open = info[8 + 4 * c:12 + 4 * c]
        colour = palette[COLOUR[c] >> 1]
        scale = 2 if c == ALEX else 1
        bad = 0
        for line in range(y, y + HEIGHT[c]):
            bits = drawn_bits(c, (line - y) >> 1, held, face, eyes_open)
            # the neighbours touching this character on this line
            joins = []
            for o in range(4):
                ox, oy = box[o]
                if o != c and oy <= line < oy + HEIGHT[o]:
                    if ox + WIDTH[o] == x:
                        joins.append((x, palette[COLOUR[o] >> 1]))
                    if x + WIDTH[c] == ox:
                        joins.append((ox, palette[COLOUR[o] >> 1]))
            seam = 0
            for i in range(8 * scale):
                on = bits >> (7 - i // scale) & 1
                px = rows[line][x + i]
                if (px == colour) != bool(on):
                    if on and any(abs(x + i - j) <= 2 and px == oc for j, oc in joins) and seam < 2:
                        seam += 1
                        if seams is not None:
                            seams[0] += 1
                    else:
                        bad += 1
        # nothing in its colour on the line above or below it
        for line in (y - 1, y + HEIGHT[c]):
            if 0 <= line < 192:
                bad += sum(1 for i in range(8 * scale) if rows[line][x + i] == colour)
        errors.append(bad)
    return info, errors


# ---- shuffled: many configurations
FRAMES = 1500
dumps = list(range(30, FRAMES, 7))
res, data = run(FRAMES, ["--switch", "right_a,left_a"], dumps)   # time 16 times as fast: through a whole day
check(res.returncode == 0, "shuffled for %d frames, every frame 262 lines (%s)" % (FRAMES, res.stdout.strip().splitlines()[-1]))
palette = data["palette"]
worst = [0, 0, 0, 0]
bad_frames = 0
eyes_closed = 0
colour_misses = late = resp = streams = pf_misses = cloud_misses = 0
first_bad = None
seams = [0]
for f in data["frames"]:
    info, errors = frame_errors(f, palette, seams)
    if any(errors):
        bad_frames += 1
        if first_bad is None:
            first_bad = (f["frame"], errors, info[8:24])
    worst = [max(a, b) for a, b in zip(worst, errors)]
    eyes_closed += info[6]
    pf_misses += info[30]
    cloud_misses += info[31]
    colour_misses += info[3]
    late += info[4]
    resp += info[5]
    streams = max(streams, info[24] + 256 * info[25] + info[26] + 256 * info[27])
n = len(data["frames"])
cast_colours = {palette[c >> 1] for c in COLOUR}
clash = sum(1 for f in data["frames"] for y in range(192) if f["rows"][y][9] in cast_colours)
check(clash == 0, "the sky never takes a character's colour (%d lines did)" % clash)
check(bad_frames == 0, "every character drawn exactly in %d shuffled frames (wrong in %d; worst pixels per character %s)" % (n, bad_frames, dict(zip(NAMES, worst))))
if first_bad:
    print("     first: frame %d, wrong pixels %s, x/y/face/eyes %s" % first_bad)
print("     eyes closed for a frame: %d times in %d frames; colour changes that missed: %d; late writes: %d; moves that missed: %d" % (eyes_closed, n, colour_misses, late, resp))
print("     seam pixels where two touching characters share a colour register: %d" % seams[0])
print("     the most stream bytes in a frame: %d of 3900; star writes that found no room: %d; cloud lines left off: %d" % (streams, pf_misses, cloud_misses))
check(resp == 0, "no sprite move ever missed its line")

# ---- the ARM's time: instructions per frame, all of it in vertical blank
ARM_BUDGET = 75000                  # a call: overscan's or vertical blank's
res = subprocess.run(["node", os.path.join(HERE, "run.mjs"), ROM, "--frames", "600",
                      "--switch", "right_a", "--arm-count", "--quiet"], capture_output=True, text=True)
line = [l for l in res.stdout.splitlines() if l.startswith("ARM instructions")][0]
most = int(line.split("most ")[1].split(",")[0])
check(most <= ARM_BUDGET, "the ARM's busiest call: %d instructions, within %d (%s)" % (most, ARM_BUDGET, line.split(": ", 1)[1]))

# ---- the stick moves the held one, fire changes who is held, SELECT the sky
res, data = run(80, ["--hold", "right"], [])
info = data["ram"][INFO:INFO + 32]
check(info[8] > 30, "the stick moves Stella right (x %d)" % info[8])
res, data = run(80, ["--tap", "fire@20-30"], [])
check(data["ram"][INFO + 2] == 1, "fire passes the stick to Alex")
res, data = run(80, ["--select", "20-30", "--select", "40-50"], [])
check(data["ram"][INFO + 1] == 3, "SELECT twice: the fade to night")

# ---- the time of day runs on the clock: the top band, sampled through a
# whole cycle at 16 times the speed, passes through day, dusk, night, dawn
# and day again, a step at a time
frames = list(range(10, 720, 5))
res, data = run(720, ["--switch", "left_a"], frames)
top = [f["rows"][2][80] for f in data["frames"]]
pal = data["palette"]
lum = {p: (i * 2 >> 1) & 7 for i, p in enumerate(pal)}
kinds = len(set(top))
darkest = min(lum[p] for p in top)
check(kinds >= 6 and darkest == 0,
      "a whole day passes: the top band took %d colours, down to black at night" % kinds)
jumps = sum(1 for a, b in zip(top, top[1:]) if a != b and abs(lum[a] - lum[b]) > 2)
check(jumps == 0, "it fades a brightness step at a time (%d bigger jumps)" % jumps)

print("%d check%s failed" % (failures, "" if failures == 1 else "s") if failures else "all checks passed")
sys.exit(1 if failures else 0)
