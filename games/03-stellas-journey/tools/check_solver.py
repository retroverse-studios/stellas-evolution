#!/usr/bin/env python3
"""Check the solver against a room with a dead end in it.

A solver that reports no dead ends is only worth believing if it finds
one that is there. This builds a cartridge of its own, in build/trap,
whose second room is tools/genroom.py's "trap": two blocks with a pit
between them that nobody can climb out of. Then:

- the solver must find a route that finishes the trap room (it can be
  finished: nobody has to go into the pit);
- `--dead` must report the pit, for every one of the three, and nothing
  else.

Not part of `make`: it takes a few minutes.

    python3 tools/check_solver.py
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
OUT = os.path.join(GAME, "build", "trap")


def run(*cmd, **kw):
    return subprocess.run(cmd, cwd=GAME, capture_output=True, text=True, **kw)


def main():
    os.makedirs(OUT, exist_ok=True)
    for f in ("journey.asm", "sound.asm", "menu.asm", "closing.asm", "title.asm", "vcs.h"):
        shutil.copy(os.path.join(GAME, "src", f), OUT)
    g = run(sys.executable, "tools/genroom.py", "src/journey.asm", f"{OUT}/world.inc", f"{OUT}/worldp.inc",
            "--world", "bigger", "trap", "--pack", "--banks", f"{OUT}/world2.inc", f"{OUT}/world3.inc",
            "--rules", f"{OUT}/worldp4.inc")
    g2 = run(sys.executable, "tools/genstory.py", f"{OUT}/story.inc", f"{OUT}/storyat.inc", "bigger", "trap")
    a = subprocess.run(["dasm", "journey.asm", "-f3", "-v0", "-otrap.bin", "-strap.sym"], cwd=OUT,
                       capture_output=True, text=True)
    if g.returncode or g2.returncode or "Complete" not in a.stdout:
        sys.exit(f"check_solver: the trap cartridge did not build\n{g.stdout}{g.stderr}{g2.stderr}{a.stdout}")
    routes = f"{OUT}/routes.json"
    if os.path.exists(routes):
        os.remove(routes)
    s = run(sys.executable, "tools/solve.py", f"{OUT}/trap.bin", f"{OUT}/trap.sym", "--routes", routes, "--quiet")
    print(s.stdout.strip())
    fails = []
    if s.returncode:
        fails.append("the solver found no route through the trap room")
    d = run(sys.executable, "tools/solve.py", f"{OUT}/trap.bin", f"{OUT}/trap.sym", "--routes", routes,
            "--dead", "--room", "1")
    print(d.stdout.strip())
    ends = [ln for ln in d.stdout.splitlines() if "DEAD END?" in ln]
    for who in ("Stella", "Alex", "Marcus"):
        if not any(who in ln and "feet at 248" in ln for ln in ends):
            fails.append(f"the pit was not reported for {who}")
    if any("feet at 248" not in ln for ln in ends):
        fails.append("something other than the pit was reported")
    for f in fails:
        print("FAIL:", f)
    print("the solver finds the trap room's dead end, and only that" if not fails else "solver check FAILED")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
