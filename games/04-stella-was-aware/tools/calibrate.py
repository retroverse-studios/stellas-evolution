"""The event kernel's calibration (decision #105): where writes timed to a
cycle land on the screen. src/arm/kernel.h and src/arm/proto1.c assume

    a colour write finishing at cycle s changes pixels from 3s - 68
    a sprite strobed at s is drawn from 3s - 63, a missile from 3s - 64

This runs build/cal.bin (src/arm/cal.c) and fails if any of it moves.

    python3 tools/calibrate.py build/cal.bin
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
with tempfile.TemporaryDirectory() as tmp:
    out = os.path.join(tmp, "cal.json")
    res = subprocess.run(["node", os.path.join(HERE, "run.mjs"), sys.argv[1], "--frames", "10",
                          "--dump", out, "--quiet"], capture_output=True, text=True)
    print(res.stdout.strip().splitlines()[-1])
    rows = json.load(open(out))["rows"]


def first_lit(y):
    for x, p in enumerate(rows[y]):
        if p:
            return x
    return None


bad = 0
seen = {"colour": 0, "sprite": 0, "missile": 0}
for line in range(48):              # background white from cycle 24 + line
    s, x = 24 + line, first_lit(line)
    if x is not None and x >= 8:    # writes that fit; the rest leave the line black
        seen["colour"] += 1
        bad += x != 3 * s - 68
for k in range(48):                 # P0 strobed on line 50 + 2k at cycle 24 + k
    s, x = 24 + k, first_lit(51 + 2 * k)
    if x is not None and s >= 26 and s <= 70 and (k == 0 or first_lit(49 + 2 * k) != x):
        seen["sprite"] += 1
        bad += x != 3 * s - 63
for k in range(23):                 # M0 strobed on line 146 + 2k at cycle 24 + k
    s, x = 24 + k, first_lit(147 + 2 * k)
    if x is not None and s >= 26 and (k == 0 or first_lit(145 + 2 * k) != x):
        seen["missile"] += 1
        bad += x != 3 * s - 64
print("measured %d colour writes, %d sprite and %d missile strobes; %d off the formulas"
      % (seen["colour"], seen["sprite"], seen["missile"], bad))
ok = res.returncode == 0 and bad == 0 and min(seen.values()) >= 20
print("ok" if ok else "FAILED")
sys.exit(0 if ok else 1)
