#!/usr/bin/env python3
"""The rules port (src/arm/rules.c) against Game 3's ROM, frame by frame.

Game 3's cartridge is played on the headless console (its tools/solve.py
Player, fast: the rules alone, as the solver plays them), and
build/rules_host, which is rules.c compiled for the Mac, is given the
same room, the same starting state, copied out of the ROM's RAM, and the
same stick and fire, frame by frame. Every field the port keeps is
compared after every frame, and the first difference fails the check.

The room's boxes, bands and solids are read out of the ROM image itself
(the rules bank the room is in), not from tools/genroom.py, so the port
is fed what the 6502 reads.

THE CASES
  scripted   short input scripts played from the start of every room:
             walks, jumps, ledges, handing over in the air (the half-rate
             fall of the one let go), jumping into friends, Flicker
             walking and jumping with riders
  routes     tools/routes.json, every room's route played move by move:
             stacks, heads, switches, gates and the glow
  fuzz       seeded random sticks and fire from the start of every room
             and from points along the routes
  placed     characters poked into the ROM's RAM where few routes or
             fuzz take them (a tower of four; a stack beside a solid)
  solids     only Headroom has a solid in the game, so a copy of the ROM
             is patched to make two more boxes solid, and fuzz is played
             in it from the same points

THE ONE ROOM. A gate, a hand-over to someone in the other room, or the
next room after the glow is a room change, which the port reports and
does not do: the frame it happens on, both must report it, and the case
ends there. The next case starts from the ROM's state in the new room.
A new room's hold on its homes (the camera's pan, when the stick is dead)
is not ported: frames in it are played but not compared.

GRAVITY (#103, #110). The rules never learn which way down points: a
room that falls another way is the same table, drawn through another
frame. So there is nothing to match against the ROM here, and the
checks are of the layer around the rules:
  rects      every frame's rectangle mapping, against the same mapping
             written out again here, and back again
  rooms      every room of the game turned over (rules_flip_room), against
             the same mirror written out here, and turned back to itself
  casts      recorded ROM states at the moment of a turn
             (rules_flip_world), against the same mirror written out here
  plays      a room built to be its own twin, played across a turn:
             the cast falls up and stands on the ceiling, a jump keeps
             its speed, a tower arrives upside down, a second turn puts
             everything back

A BUG IN GAME 3 THIS FOUND, fixed there (decision #109). The solids list
ended at the first byte with bit 7 set (`bmi`), and Headroom's ceiling is
box 148 of its rules bank, so the list looked empty and the ceiling was
never solid. Game 3 now stops at the end marker, 255, and so does the
port.

    python3 tools/check_rules.py [--quick]
"""
import argparse
import os
import random
import subprocess
import sys

sys.dont_write_bytecode = True                  # nothing into Game 3's tools/
HERE = os.path.dirname(os.path.abspath(__file__))
G4 = os.path.dirname(HERE)
G3 = os.path.normpath(os.path.join(G4, "..", "03-stellas-journey"))
sys.path.insert(0, os.path.join(G3, "tools"))
import vcs  # noqa: E402
from solve import Player, load_routes  # noqa: E402

ROM = os.path.join(G3, "build", "journey.bin")
SYM = os.path.join(G3, "build", "journey.sym")
HOST = os.path.join(G4, "build", "rules_host")

HEIGHT = [9, 3, 6, 4]
WIDTH = [8, 16, 8, 6]
NAMES = ["Stella", "Alex", "Marcus", "Flicker"]
CHAR_FIELDS = ["x", "y", "ylo", "vy", "on_ground", "face", "on_head", "heads", "check_x", "check_y"]
WORLD_FIELDS = ["active", "fire_prev", "frame", "moved", "fused", "froot", "home_mask", "on_sw",
                "back_n", "done"]
FIELDS = [f"{n}[{c}]" for c in range(4) for n in CHAR_FIELDS] + WORLD_FIELDS
BITS = {"L": 1, "R": 2, "D": 4, "U": 8}
FIRE = 16
# the patched copy: two boxes of bank 1 made solid, each 192 to 200 (as
# Headroom's ceiling is), each the only solid of its room
PATCH = {0: 22, 4: 125}                         # room: box


def build_host():
    os.makedirs(os.path.join(G4, "build"), exist_ok=True)
    subprocess.run(["cc", "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror", "-o", HOST,
                    os.path.join(HERE, "rules_host.c")], check=True)


def check_arm():
    """rules.c as the ARM build compiles it: Thumb, freestanding, no
    library helper (no division, no memset or memcpy) linked in. The
    size of its code, or None without the ARM compiler."""
    gcc = "arm-none-eabi-gcc"
    path = "/opt/homebrew/bin:" + os.environ.get("PATH", "")
    env = dict(os.environ, PATH=path)
    obj = os.path.join(G4, "build", "rules.o")
    try:
        subprocess.run([gcc, "-mcpu=arm7tdmi", "-mthumb", "-O2", "-ffixed-r8", "-ffixed-r9",
                        "-ffixed-r10", "-ffixed-r11", "-std=c11", "-ffreestanding", "-fno-builtin",
                        "-fno-tree-loop-distribute-patterns", "-Wall", "-Wextra", "-Werror", "-c",
                        os.path.join(G4, "src", "arm", "rules.c"), "-o", obj], check=True, env=env)
    except FileNotFoundError:
        return None
    nm = subprocess.run(["arm-none-eabi-nm", obj], capture_output=True, text=True, env=env,
                        check=True).stdout
    bad = [ln for ln in nm.splitlines() if any(w in ln for w in ("__aeabi", "memset", "memcpy", "__div"))]
    if bad:
        sys.exit("check_rules: rules.c needs library helpers on the ARM: " + "; ".join(bad))
    size = subprocess.run(["arm-none-eabi-size", obj], capture_output=True, text=True, env=env,
                          check=True).stdout.split("\n")[1].split()
    return int(size[0]), int(size[1]), int(size[2])


def build_rom():
    if not os.path.exists(ROM):
        env = dict(os.environ, PATH="/opt/homebrew/bin:" + os.environ.get("PATH", ""))
        subprocess.run(["make", "build/journey.bin"], cwd=G3, check=True, env=env)


def bits(stick, fire):
    return sum(BITS[k] for k in stick) | (FIRE if fire else 0)


class Console:
    """Game 3 played on the headless console, recording every frame it
    can compare as a case: the room, the state it began from, the input
    and the ROM's state after each frame."""

    def __init__(self, rom, sym):
        self.rom, self.sym = rom, sym
        self.p = Player(rom, sym)
        self.p.start()
        self.p.fast = True
        self.cases = []
        self.case = None
        self.label = "start"
        self.count = {}
        self.unlive = 0
        real = self.p.tick

        def tick(stick="", fire=False):
            self._tick(real, stick, fire)
        self.p.tick = tick

    # ---- the ROM's state
    def sc(self, name, i=0):
        return self.p.r.m.sc[(self.sym[name] & 0x7F) + i]

    def ram(self, name, i=0):
        return self.p.r.m.m[self.sym[name] + i]

    def table(self, name, i, bank):
        return self.rom[bank * 4096 + self.sym[name] - 0xF000 + i]

    def char(self, c):
        vy = self.ram("CharVYHi", c) << 8 | self.ram("CharVYLo", c)
        return [self.ram("CharX", c), self.ram("CharY", c), self.ram("CharYLo", c),
                vy - 0x10000 if vy & 0x8000 else vy, self.ram("OnGround", c),
                self.ram("CharFace", c), self.ram("OnHead", c), self.sc("HeadsW", c),
                self.sc("CheckXW", c), self.sc("CheckYW", c)]

    def state(self):
        out = []
        for c in range(4):
            out += self.char(c)
        return out + [self.ram("Active"), self.ram("FirePrev"), self.ram("FrameCtr"),
                      self.ram("Moved"), self.ram("Fused"), self.ram("FRoot"),
                      self.ram("HomeMask"), self.sc("OnSwW"), self.ram("BackN"), self.sc("DoneW")]

    def start_text(self):
        s = self.state()
        chars = [" ".join(map(str, s[c * 10:c * 10 + 10])) for c in range(4)]
        g = dict(zip(WORLD_FIELDS, s[40:]))
        return "\n".join(chars) + "\n" + " ".join(str(v) for v in [
            g["active"], g["fire_prev"], g["frame"], g["moved"], g["fused"], g["froot"],
            g["home_mask"], g["on_sw"], self.sc("HereW"), self.sc("CastW"), g["back_n"], g["done"]])

    def room_text(self):
        """The room the rules see, read out of the ROM image as the 6502
        reads it."""
        p, room = self.p, self.p.room()
        bank = self.sc("RulesBankW")
        bp = self.ram("BandP") | self.ram("BandP", 1) << 8
        bs = list(self.rom[bank * 4096 + bp - 0xF000:][:33])
        base, n = bs[0], bs[32] - bs[0]
        boxes = [[self.table(t, base + b, bank) for t in ("BoxTop", "BoxBot", "BoxL", "BoxR")]
                 for b in range(n)]
        sols, i = [], self.sc("SolidAtW")
        while self.table("SolidsAll", i, bank) != 255:         # as the ROM: up to the
            sols.append(self.table("SolidsAll", i, bank) - base)  # end marker (#109)
            i += 1
        assert all(0 <= s < n for s in sols), "a solid outside its room"
        lines = ["room", f"boxes {n}"] + [" ".join(map(str, b)) for b in boxes]
        lines += ["bands " + " ".join(str(v - base) for v in bs),
                  f"solids {len(sols)} " + " ".join(map(str, sols)),
                  f"limits {self.sym['SOLID_TOP']} {self.sym['SOLID_BOT']}",
                  # the walls: Game 3's MIN_X, and the right one its MaxXTbl's 156
                  f"walls {self.sym['MIN_X']} 156",
                  "static {} {} {} {} {}".format(1 if self.sc("PlainW") & 0x80 else 0,
                                                 *(self.sc(k) for k in ("CorTopW", "CorBotW", "CorLW", "CorRW"))),
                  "homes " + " ".join(f"{self.sc('HomeYW', c)} {self.sc('HomeLW', c)} {self.sc('HomeRW', c)}"
                                      for c in range(4)),
                  "switch {} {} {} {}".format(*(self.table(t, room, 3) for t in ("SwTop", "SwL", "SwR", "SwFlick"))),
                  f"done {self.table('DoneMask', room, 3)}",
                  f"gate {self.table('GateSide', room, bank)} {self.sym['GATE_TOP']}"]
        return "\n".join(lines), [b[0] for b in boxes], [boxes[s] for s in sols]

    def live(self):
        """The stick is live: not the opening, not a new room's hold."""
        return not self.ram("PanT") and not self.sc("OpenW") and not self.sc("JobW") \
            and not self.sc("TitleW")

    def place(self, chars, active, fused, froot):
        """Stand characters where a case wants them: {c: (x, y, on_head)},
        each standing still, with the stack and its footings as FindStacks
        would leave them. Both sides start from what this makes."""
        m, sc = self.p.r.m.m, self.p.r.m.sc
        for c, (x, y, head) in chars.items():
            for name, v in (("CharX", x), ("CharY", y), ("CharYLo", 0), ("CharVYHi", 0),
                            ("CharVYLo", 0), ("OnGround", 1), ("OnHead", head)):
                m[self.sym[name] + c] = v
            sc[(self.sym["HeadsW"] & 0x7F) + c] = head
        for name, v in (("Active", active), ("Fused", fused), ("FRoot", froot), ("Moved", 0)):
            m[self.sym[name]] = v

    # ---- recording
    def begin(self, label):
        """Cases from here on are called label (and numbered)."""
        self.end()
        self.label = label

    def end(self):
        if self.case and self.case["frames"]:
            self.cases.append(self.case)
        self.case = None

    def _tick(self, real, stick, fire):
        p = self.p
        if not self.live():
            self.end()
            self.unlive += 1
            real(stick, fire)
            return
        if self.case is None:
            k = self.count[self.label] = self.count.get(self.label, 0) + 1
            text, tops, solids = self.room_text()
            self.case = {"name": f"{self.label}.{k}", "room": p.room(), "room_text": text,
                         "start": self.start_text(), "before": self.state(),
                         "frames": [], "solids": solids}
        room = p.room()
        before = self.state()
        real(stick, fire)
        job = p.room() != room
        self.case["frames"].append((bits(stick, fire), job, None if job else self.state(), before))
        if job:
            self.end()

    # ---- playing
    def play(self, script):
        for stick, fire in script:
            self.p.tick(stick, fire)
        self.end()


# ---------------------------------------------------------------- inputs

def S(stick="", n=1, fire=False):
    return [(stick, fire)] * n


def press(stick=""):
    """A fresh press: fire with the stick, then let go."""
    return [(stick, True), (stick, False)]


def scripts(cast):
    """The scripted cases, played from the start of a room."""
    out = {
        "walk": S("R", 40) + S("", 5) + S("L", 80) + S("", 5) + S("R", 40),
        "jump": press() + S("", 50) + press("R") + S("R", 50) + press("L") + S("L", 50),
        "ledges": S("L", 160) + S("R", 320) + S("L", 160) + S("", 30),
        "jump-into-friends": (press("R") + S("R", 30)) * 6 + (press("L") + S("L", 30)) * 6 + S("", 30),
        # a jump, then down and fire: the one let go falls at half rate,
        # two frames' worth every other frame
        "hand-over-in-air": (press() + S("", 2) + press("D") + S("", 60)) * 4,
        "hand-over-round": (press("D") + S("", 3)) * 8,
        "everyone": sum([press("D") + S("", 2) + press() + S("", 40) + press("R") + S("R", 30)
                         + S("", 20) + press("L") + S("L", 30) + S("", 20) for _ in range(4)], []),
        "up-and-down": S("U", 20) + S("D", 20) + S("LU", 30) + S("RD", 30) + S("LR", 20),
    }
    if cast & 8:
        # Flicker (three hand-overs from Stella) walks and jumps under and
        # into the others, then each of them in turn jumps onto it, and it
        # walks and jumps with whoever rides
        take_flicker = (press("D") + S("", 2)) * 3
        ride = (press("R") + S("R", 25)) * 3 + (press("L") + S("L", 25)) * 3
        out["flicker"] = take_flicker + ride + S("", 30) \
            + sum([press("D") + S("", 2) + press("R") + S("R", 20) + press("L") + S("L", 20)
                   for _ in range(4)], []) \
            + S("R", 60) + S("L", 60) + press() + S("", 40) + press() + S("R", 40)
    return out


# PLACED CASES: positions poked into the ROM's RAM at a room's start,
# for what the routes and the fuzz seldom or never do. Each is (room,
# patched, name, {who: (x, y, on_head)}, held, Fused, FRoot, script).
# Room 4 (the fifth) has Flicker, the static, a floor at 248 and a ledge
# at 208 (x 16-48) beside box 125 (x 56-104, top 192), which the patched
# copy makes solid down to 200.
NOBODY = 255
TOWER = {1: (70, 245, NOBODY), 3: (75, 241, 1), 2: (74, 235, 3), 0: (73, 226, 2)}
PLACED = [
    # four high, Flicker second: the stack is everyone, so no friend is
    # outside it to block; it walks, jumps whole, and its top jumps off
    (4, False, "tower", TOWER, 3, 15, 1,
     S("R", 40) + S("L", 90) + press() + S("", 40) + press("R") + S("R", 30)
     + (press("D") + S("", 2)) * 3 + press() + S("", 40) + press("L") + S("L", 30) + S("", 20)
     + (press("D") + S("", 2)) * 2 + press() + S("", 60)),
    # Stella on Flicker, both in the static (168-176, x 48-112) on the
    # ledge at 176: Flicker's stack phases, but the top jumping off is
    # out of it at once, and goes back instead of jumping
    (4, False, "static-jump-off", {3: (70, 172, NOBODY), 0: (69, 163, 3), 1: (130, 245, NOBODY),
                                   2: (140, 242, NOBODY)}, 0, 9, 3,
     press() + S("", 30) + (press("D") + S("", 2)) * 3 + S("L", 30) + press() + S("", 40)),
    # Flicker and Alex (wide) on the ledge, Alex's right overhanging the
    # solid while Flicker is clear of it: the whole stack's jump bumps
    # on it by Alex alone
    (4, True, "overhang", {3: (42, 204, NOBODY), 1: (41, 201, 3), 0: (130, 239, NOBODY),
                           2: (140, 242, NOBODY)}, 3, 10, 3,
     press() + S("", 40) + press("D") + S("", 2) + press() + S("", 40)),
    # Marcus on Flicker on the ledge, level with the solid: the stack's
    # walk stops at its left edge by Marcus alone, then it jumps under it
    (4, True, "stack-walk", {3: (40, 204, NOBODY), 2: (40, 198, 3), 0: (130, 239, NOBODY),
                             1: (136, 245, NOBODY)}, 2, 12, 3,
     S("R", 30) + S("L", 10) + S("R", 20) + press("R") + S("R", 40) + S("", 20)),
]

STICKS = ["", "", "", "L", "R", "L", "R", "D", "U", "LD", "RD", "LR", "LU", "RU"]


def fuzz(rng, n):
    """Random sticks held for random lengths, and fire pressed and let
    go at random (down and fire hands over)."""
    out, fire = [], False
    while len(out) < n:
        stick = rng.choice(STICKS)
        for _ in range(rng.randint(1, 30)):
            if rng.random() < (0.3 if fire else 0.08):
                fire = not fire
            out.append((stick, fire))
    return out[:n]


# ---------------------------------------------------------------- the port

def run_host(cases, extra=""):
    """The cases through build/rules_host, and whatever else the feed asked
    for: (each case's lines, {"flips": {name: [(frames run, the cast as the
    turn left it)]}, "rects": [...], "rooms": [[line, ...], ...]})."""
    feed = []
    for c in cases:
        feed += [c["room_text"], f"case {c['name']}", c["start"]]
        if c.get("turns"):
            feed += [f"flipat {at} {t} {b}" for at, t, b in c["turns"]]
        feed += [f"frames {len(c['frames'])}", " ".join(str(f[0]) for f in c["frames"])]
    r = subprocess.run([HOST], input="\n".join(feed) + "\n" + extra, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"check_rules: rules_host failed: {r.stderr}")
    out, side, cur, room = {}, {"flips": {}, "rects": [], "rooms": []}, None, None
    for line in r.stdout.splitlines():
        if line.startswith("case "):
            cur = out[line[5:]] = []
            side["flips"][line[5:]] = []
        elif line.startswith("flip "):
            side["flips"][next(reversed(out))].append((len(cur), list(map(int, line.split()[1:]))))
        elif line.startswith("rect "):
            side["rects"].append(list(map(int, line.split()[1:])))
        elif line.startswith("R "):
            if room is None or line == "R room":   # each turned room starts with "room"
                room = []
                side["rooms"].append(room)
            room.append(line[2:])
            continue
        else:
            cur.append(list(map(int, line.split())))
        room = None
    return out, side


def show(stick_bits):
    s = "".join(k for k, b in BITS.items() if stick_bits & b)
    return (s or "-") + ("+fire" if stick_bits & FIRE else "")


def compare(cases, got):
    """The first difference, or None; and the frames compared."""
    n = 0
    for c in cases:
        mine = got.get(c["name"], [])
        for i, (inp, job, rom, _) in enumerate(c["frames"]):
            if i >= len(mine):
                return (f"{c['name']} (room {c['room'] + 1}), frame {i + 1}: the port stopped early "
                        f"(it asked for a room change the frame before)"), n
            cjob, cstate = mine[i][0], mine[i][1:]
            if job or cjob:
                if not (job and cjob):
                    return (f"{c['name']} (room {c['room'] + 1}), frame {i + 1}, input {show(inp)}: "
                            f"room change: ROM {'yes' if job else 'no'}, port job {cjob}"), n
                n += 1
                break
            for f, a, b in zip(FIELDS, rom, cstate):
                if a != b:
                    return (f"{c['name']} (room {c['room'] + 1}), frame {i + 1}, input {show(inp)}: "
                            f"{f}: ROM {a}, port {b}"), n
            n += 1
    return None, n


# ---------------------------------------------------------------- coverage

def coverage(cases, cov):
    """Which rules the cases made happen, from the ROM's own states."""
    def hit(k, v=1):
        cov[k] = cov.get(k, 0) + v
    for c in cases:
        for inp, job, after, before in c["frames"]:
            if job:
                hit("room change (gate, hand-over or next room)")
                continue
            b = dict(zip(FIELDS, before))
            a = dict(zip(FIELDS, after))
            act = b["active"]
            fused_b, fused_a = b["fused"], a["fused"]
            for ch in range(4):
                g = lambda d, f: d[f"{f}[{ch}]"]
                if g(b, "on_ground") and not g(a, "on_ground"):
                    hit("walk off a ledge" if g(a, "vy") >= 0 else "jump")
                if not g(b, "on_ground") and g(a, "on_ground") and a["back_n"] == b["back_n"]:
                    hit("land on a friend's head" if g(a, "on_head") != 255 else "land on a box")
                # in the air with no speed, below the room's top, not
                # carried and not sent back: a head on a solid's underside
                # (no jump's speed is ever exactly 0 at its peak: they are
                # not multiples of gravity)
                if g(a, "vy") == 0 and not g(a, "on_ground") and g(a, "y") \
                        and a["back_n"] == b["back_n"] and not (fused_a >> ch & 1 and g(a, "on_head") != 255):
                    hit("bump on a solid")
                    if ch == b["froot"] and bin(fused_b).count("1") > 1:
                        hit("a stack bumps on a solid")
                if a["moved"] >> ch & 1 and ch != act and not g(a, "on_ground"):
                    hit("half-rate fall, nobody holding")
                if ch != b["froot"] and fused_b >> ch & 1 and fused_a >> ch & 1 \
                        and g(b, "on_head") != 255 and g(a, "y") != g(b, "y"):
                    hit("carried up or down by Flicker's stack")
                if ch != b["froot"] and fused_b >> ch & 1 and g(a, "x") != g(b, "x") \
                        and g(b, "on_head") != 255:
                    hit("carried along by Flicker's stack")
            if a["active"] != act:
                hit("hand over")
            if fused_a & ~fused_b:
                hit("joins Flicker's stack")
            if fused_b & ~fused_a:
                hit("leaves Flicker's stack")
            r = b["froot"]
            if bin(fused_b).count("1") > 1 and b[f"on_ground[{r}]"] and not a[f"on_ground[{r}]"] \
                    and a[f"vy[{r}]"] < 0:
                hit("Flicker's stack jumps as one")
            if a["back_n"] != b["back_n"]:
                hit("the static sends back")
            if a["home_mask"] & ~b["home_mask"]:
                hit("home")
            if a["on_sw"] & ~b["on_sw"]:
                hit("onto the switch")
            if a["done"] and not b["done"]:
                hit("room finished")
            stick = inp & 3
            if stick in (1, 2) and fused_b >> act & 1:
                for ch in range(4):
                    if fused_b >> ch & 1 and a[f"x[{ch}]"] == b[f"x[{ch}]"]:
                        y0, x1 = b[f"y[{ch}]"], a[f"x[{ch}]"]
                        for top, bot, left, right in c["solids"]:
                            if top < y0 + HEIGHT[ch] and bot > y0 and \
                                    ((stick == 2 and x1 + WIDTH[ch] == left) or (stick == 1 and x1 == right)):
                                hit("a stack's walk stopped by a solid")
            # a walk stopped short by a friend, or by a solid
            if stick in (1, 2) and not fused_b >> act & 1 and b[f"on_ground[{act}]"]:
                x0, x1 = b[f"x[{act}]"], a[f"x[{act}]"]
                y0 = b[f"y[{act}]"]
                for o in range(4):
                    if o == act or not (a[f"y[{o}]"] < y0 + HEIGHT[act] and a[f"y[{o}]"] + HEIGHT[o] > y0):
                        continue
                    edge = (x1 + WIDTH[act] == a[f"x[{o}]"]) if stick == 2 else (a[f"x[{o}]"] + WIDTH[o] == x1)
                    if edge and x1 == x0:
                        hit("blocked by a friend")
                for top, bot, left, right in c["solids"]:
                    if top < y0 + HEIGHT[act] and bot > y0 and \
                            ((stick == 2 and x1 + WIDTH[act] == left) or (stick == 1 and x1 == right)):
                        hit("walk stopped by a solid")


NEEDED = ["walk off a ledge", "jump", "land on a box", "land on a friend's head",
          "half-rate fall, nobody holding", "hand over", "blocked by a friend",
          "joins Flicker's stack", "leaves Flicker's stack", "Flicker's stack jumps as one",
          "carried up or down by Flicker's stack", "carried along by Flicker's stack",
          "the static sends back", "home", "onto the switch", "room finished",
          "room change (gate, hand-over or next room)"]
NEEDED_SOLID = ["bump on a solid", "walk stopped by a solid", "a stack bumps on a solid",
                "a stack's walk stopped by a solid"]


# ---------------------------------------------------------------- gravity
#
# The frame on the screen, and the turn, each written out again here in
# the plainest way, to be compared with rules.c's.

GRAVITY = ["down", "up", "left", "right"]


def rect_to_screen(g, w, h, x, y, cw, ch):
    """(sx, sy, sw, sh) of a frame rectangle on a screen w by h, or None
    if it does not fit whole."""
    across, tall = 2 * y + 2 * ch, 2 * ch
    if g == 0:
        out = x, 2 * y, cw, tall
    elif g == 1:
        out = x, h - across, cw, tall
    elif g == 2:
        out = w - across, x, tall, cw
    else:
        out = 2 * y, h - x - cw, tall, cw
    return out if 0 <= out[0] and 0 <= out[1] and out[0] + out[2] <= w and out[1] + out[3] <= h else None


def check_rects():
    """Every frame's rectangle mapping, on a one-screen room and on a room
    four screens tall, against the same mapping here and back again."""
    rects, feed, bad = [], [], []
    for w, h in ((160, 192), (160, 512)):
        for g in range(4):
            for x in (0, 3, 4, 20, 100, 150, 156, 172, 188, 200, 250):
                for y in (0, 1, 4, 40, 67, 68, 71, 76, 80, 100, 120):
                    for cw, ch in ((6, 4), (8, 9), (16, 3), (8, 6), (18, 9), (12, 12)):
                        rects.append((g, w, h, x, y, cw, ch))
                        feed.append(f"rect {g} {w} {h} {x} {y} {cw} {ch}")
    _, side = run_host([], "\n".join(feed))
    got = side["rects"]
    if len(got) != len(rects):
        sys.exit(f"check_rules: rects: {len(rects)} asked for, {len(got)} answered")
    for (g, w, h, x, y, cw, ch), line in zip(rects, got):
        mine = rect_to_screen(g, w, h, x, y, cw, ch)
        _, sx, sy, sw, sh, bx, by, bw, bh, to, back, same = line
        theirs = (sx, sy, sw, sh) if to else None
        fits = mine is not None
        # ... and back again only if it is also a place the frame can hold:
        # x and y are bytes
        in_frame = x + cw < 256 and y + ch < 256
        if mine != theirs or fits != bool(to) or (fits and in_frame) != bool(back) or (fits and in_frame and not same):
            bad.append(f"{GRAVITY[g]} on {w} by {h}: ({x}, {y}, {cw}, {ch}) -> {theirs}, "
                       f"here {mine} (to {to}, back {back}, same {same})")
    return len(rects), bad


def parse_room(lines):
    """The room's text as read_room reads it: a dict of its lines."""
    it = iter(lines)
    assert next(it) == "room"
    r = {"boxes": []}
    for line in it:
        w = line.split()
        if w[0] == "boxes":
            for _ in range(int(w[1])):
                r["boxes"].append(list(map(int, next(it).split())))
        elif w[0] == "bands":
            r["bands"] = list(map(int, w[1:]))
        elif w[0] == "solids":
            r["solids"] = list(map(int, w[2:]))     # after their number
        else:
            r[w[0]] = list(map(int, w[1:]))
    return r


def flip_room(room, t, b):
    """The room turned over within [t, b], as rules_flip_room has it: its
    text, in the host's room format."""
    total = (t + b) & 255
    homes = [room["homes"][3 * c:3 * c + 3] for c in range(4)]     # y, left, right
    boxes = sorted((((total - bb) & 255, (total - tt) & 255, l, rr, i)
                    for i, (tt, bb, l, rr) in enumerate(room["boxes"])), key=lambda e: e[0])
    where = {e[4]: i for i, e in enumerate(boxes)}
    tops = [e[0] for e in boxes]
    solids = [where[i] for i in room["solids"]]
    st = room["static"]
    sw = room["switch"]
    out = [
        "room", f"boxes {len(boxes)}"] + [" ".join(map(str, e[:4])) for e in boxes] + [
        "bands " + " ".join(str(sum(1 for tt in tops if tt < 8 * k)) for k in range(32)) + f" {len(tops)}",
        f"solids {len(solids)}" + (" " + " ".join(map(str, solids)) if solids else ""),
        "limits " + " ".join(map(str, tight(solids, boxes))),
        "walls " + " ".join(map(str, room["walls"])),
        "static " + " ".join(map(str, [st[0], (total - st[2]) & 255, (total - st[1]) & 255] + st[3:])),
        "homes " + " ".join(str(v) for c in range(4)
                            for v in (((total - homes[c][0] - HEIGHT[c]) & 255 if (homes[c][1] or homes[c][2]) else 0),
                                      homes[c][1], homes[c][2])),
        "switch " + " ".join(map(str, [((total - sw[0]) & 255 if sw[0] else 0)] + sw[1:])),
        "done " + " ".join(map(str, room["done"])),
        "gate " + " ".join(map(str, [room["gate"][0], (total - room["gate"][1]) & 255])),
    ]
    return out


def tight(solids, boxes):
    """The turned room's solid limits: this room's solids alone."""
    if not solids:
        return [255, 0]
    return [min(boxes[i][0] for i in solids), max(boxes[i][1] for i in solids)]


def with_limits(lines, limits):
    out = list(lines)
    for i, line in enumerate(out):
        if line.startswith("limits "):
            out[i] = "limits " + " ".join(map(str, limits))
    return out


def room_key(lines):
    """What the rules read of a room, without an order among boxes of one
    top (which they never tell apart: a landing takes the first that
    overlaps, and all of one top land at the same height)."""
    r = parse_room(lines)
    boxes = sorted(tuple(b) for b in r["boxes"])
    return {"boxes": boxes, "bands": r["bands"], "solids": [tuple(r["boxes"][i]) for i in r["solids"]],
            "limits": r["limits"], "walls": r["walls"], "static": r["static"], "homes": r["homes"],
            "switch": r["switch"], "done": r["done"], "gate": r["gate"]}


def check_rooms(cases):
    """Every room turned over within five spans, against the same mirror
    here; and turned twice, back to the room it came from."""
    rooms, seen = [], set()
    for c in cases:
        if c["room"] not in seen:
            seen.add(c["room"])
            rooms.append(c["room_text"].split("\n"))
    spans = [(0, 0), (16, 0), (24, 232), (7, 133), (200, 100)]
    feed, want, bad = [], [], []
    for lines in rooms:
        room = parse_room(lines)
        feed.append("\n".join(lines))
        for t, b in spans:
            feed.append(f"flip {t} {b}")
            want.append((lines, room, t, b, flip_room(dict(room), t, b)))
    _, side = run_host([], "\n".join(feed))
    got = side["rooms"]
    if len(got) != len(want):
        sys.exit(f"check_rules: rooms: {len(want)} turns asked for, {len(got)} answered")
    backs = []
    for (lines, room, t, b, mine), theirs in zip(want, got):
        km, kt = room_key(mine), room_key(theirs)
        if km != kt:
            what = next(k for k in km if km[k] != kt[k])
            bad.append(f"a room turned over within [{t}, {b}]: {what}: port {kt[what]}, here {km[what]}")
        if (t, b) == (24, 232):
            # and back again: itself, with its solids' limits tight (the
            # port makes them the room's own; Game 3's are the whole game's)
            backs.append((t, b, room_key(with_limits(lines, tight(room["solids"], room["boxes"])))))
    feed2 = "\n".join("\n".join(theirs) + f"\nflip {t} {b}" for (_, _, t, b, _), theirs in zip(want, got)
                       if (t, b) == (24, 232))
    _, side2 = run_host([], feed2)
    got2 = side2["rooms"]
    if len(got2) != len(backs):
        sys.exit(f"check_rules: rooms: {len(backs)} turns back asked for, {len(got2)} answered")
    for (t, b, was), again in zip(backs, got2):
        ka = room_key(again)
        if ka != was:
            what = next(k for k in was if ka[k] != was[k])
            bad.append(f"a room turned over twice within [{t}, {b}] is not itself: {what}: "
                       f"{ka[what]} against {was[what]}")
    return len(want), len(backs), bad


def flip_state(st, t, b):
    """The cast at the moment of the turn, as rules_flip_world has it: 50
    numbers in the host's order (each character's ten, then active
    fire_prev frame moved fused froot home_mask on_sw back_n done)."""
    total = (t + b) & 255
    out = list(st)
    for c in range(4):
        o = 10 * c
        p = ((total - HEIGHT[c]) * 256 - (st[o + 1] * 256 + st[o + 2])) & 0xFFFF
        out[o + 1:o + 10] = [p >> 8, p & 255, -st[o + 3], 0, st[o + 5], NOBODY, NOBODY,
                             st[o + 8], (total - st[o + 9] - HEIGHT[c]) & 255]
    g = st[40:]
    return out[:40] + [g[0], g[1], g[2], g[3], 8, 3, g[6], g[7], g[8], g[9]]


def start_numbers(text):
    """A start line as the frame lines have it: 50 numbers, without `here`
    and `cast`, which a frame line does not print."""
    st = [int(v) for v in text.split()]
    return st[:48] + st[50:]


def check_casts(cases, every):
    """Recorded states, one case in `every`, the room turned over under
    each at three moments and within two spans: what the port makes of
    the cast against the same mirror here. The states are the ROM's."""
    feed_cases, n = [], 0
    for c in cases[::every]:
        for at in (1, 13, 41):
            if at > len(c["frames"]) or (at > 1 and c["frames"][at - 2][2] is None):
                continue
            for t, b in ((24, 232), (7, 133)):
                feed_cases.append(dict(c, name=f"{c['name']}.t{at}.{t}", turns=[(at, t, b)]))
                n += 1
    got, side = run_host(feed_cases)
    bad = []
    for c in feed_cases:
        at, t, b = c["turns"][0]
        before = start_numbers(c["start"]) if at == 1 else c["frames"][at - 2][2]
        mine = flip_state(before, t, b)
        theirs = side["flips"].get(c["name"], [])
        if len(theirs) != 1 or theirs[0][0] != at - 1 or theirs[0][1] != mine:
            got_ = theirs[0][1] if theirs else []
            i = next((i for i, (x, y) in enumerate(zip(mine, got_)) if x != y), len(got_) - len(mine))
            bad.append(f"{c['name']}: " + (f"{FIELDS[i] if 0 <= i < 50 else 'the turn'}: port "
                                            f"{got_[i] if 0 <= i < len(got_) else None}, here "
                                            f"{mine[i] if 0 <= i < 50 else None}"))
    return n, bad


# a room built to be its own twin (top to bottom, within [0, 96]): a
# ceiling as thick as the floor, a block on the left, two ledges on the
# right, each where a turn leaves it, and the middle clear for the four.
# Its text is the host's room format.
TWIN = ["room", "boxes 5",
        "0 8 0 160", "32 32 120 152", "40 56 8 40", "64 64 120 152", "88 96 0 160",
        "bands " + " ".join(str(sum(1 for t_ in (0, 32, 40, 64, 88) if t_ < 8 * k)) for k in range(32)) + " 5",
        "solids 3 0 2 4", "limits 0 96", "walls 4 156", "static 0 0 0 0 0",
        "homes " + " ".join("0 0 0" for _ in range(4)), "switch 0 0 0 0", "done 0", "gate 0 0"]


def standing(where=None, active=0):
    """A start line for the twin room: each of the four as `where` has
    them, {c: (x, y, on_head)}, or on the floor in the clear middle;
    standing still, with the stack as FindStacks leaves it (nobody is on
    Flicker here, so Flicker is a stack of one)."""
    where = where or {}
    lines = []
    for c in range(4):
        x, y, head = where.get(c, ((52, 64, 88, 100)[c], 88 - HEIGHT[c], NOBODY))
        lines.append(" ".join(map(str, [x, y, 0, 0, 1, 1, head, head, x, y])))
    return "\n".join(lines) + f"\n{active} 128 0 0 8 3 0 0 15 15 0 0"


def play(name, start, frames, turns=()):
    return {"name": name, "room_text": "\n".join(TWIN), "start": start,
            "frames": [(i, False, None, None) for i in frames], "turns": list(turns)}


def check_plays():
    """The twin room, played across a turn within [0, 96]: the picture
    stays and down is the other way."""
    def at(st, c):
        return st[10 * c:10 * c + 10]

    def screen_top(st, c, g):
        """The top of c on the screen, in 256ths of a scanline: the
        frame's rectangle through the mapping, here."""
        y, ylo = st[10 * c + 1], st[10 * c + 2]
        if g == 0:
            return 2 * (256 * y + ylo)
        return 192 * 256 - 2 * (256 * y + ylo) - 2 * 256 * HEIGHT[c]

    # a fall of 70 du takes about 40 frames (gravity 0.1875, 3 du a frame at most)
    cases = [
        play("stand", standing(), [0] * 70, [(1, 0, 96)]),
        play("jump", standing(), [16] + [0] * 80, [(10, 0, 96)]),
        play("twice", standing(), [0] * 100, [(1, 0, 96), (20, 0, 96)]),
        play("tower", standing({0: (52, 79, NOBODY), 2: (52, 73, 0)}), [0] * 90, [(1, 0, 96)]),
    ]
    got, side = run_host(cases)
    got = {name: [line[1:] for line in lines] for name, lines in got.items()}   # without the job
    bad = []

    def want(name, cond, what):
        if not cond:
            bad.append(f"{name}: {what}")

    # standing: the turn puts everyone's top where their feet were, in
    # the air; then they fall up, stand on the ceiling, and stay
    st = got["stand"]
    flip = side["flips"]["stand"][0][1]
    want("stand", [at(flip, c)[1] for c in range(4)] == [8, 8, 8, 8] and all(at(flip, c)[4] == 0 for c in range(4)),
         f"after the turn {[at(flip, c)[1] for c in range(4)]}, on ground {[at(flip, c)[4] for c in range(4)]}")
    ceiling = [88 - h for h in HEIGHT]
    down = next((f for f in range(70) if all(at(st[f], c)[4] == 1 and at(st[f], c)[3] == 0 for c in range(4))), None)
    want("stand", down is not None, "nobody came down within 70 frames")
    for f in range(down or 0, 70):
        want("stand", [at(st[f], c)[1] for c in range(4)] == ceiling,
             f"frame {f + 1}: {[at(st[f], c)[1:5] for c in range(4)]}, wanted the ceiling {ceiling}")
    # a jump under way keeps its speed: the picture does not move at the
    # turn, and she goes on up to the ceiling
    st = got["jump"]
    flip = side["flips"]["jump"][0][1]
    before = st[8]
    want("jump", screen_top(before, 0, 0) == screen_top(flip, 0, 1),
         f"the turn moved her: {screen_top(before, 0, 0)} -> {screen_top(flip, 0, 1)} (256ths of a line)")
    want("jump", at(before, 0)[3] < 0 < at(flip, 0)[3], f"rising {at(before, 0)[3]} became {at(flip, 0)[3]}")
    landed = next((f for f in range(81) if at(st[f], 0)[4] == 1), None)
    want("jump", landed is not None and all(at(st[f], 0)[1:5] == [79, 0, 0, 1] for f in range(landed, 81)),
         f"she came down at frame {landed} with {at(st[landed - 1], 0)[1:5] if landed else None}, wanted y 79")
    # twice: the second turn puts everyone back where they began
    st = got["twice"]
    home = next((f for f in range(100) if all(at(st[f], c)[4] == 1 for c in range(4))), None)
    want("twice", home is not None, "nobody was back on the floor within 100 frames")
    for f in range(home or 0, 100):
        want("twice", [at(st[f], c)[1] for c in range(4)] == [79, 85, 82, 84],
             f"frame {f + 1}: {[at(st[f], c)[1:5] for c in range(4)]}, wanted the floor 79 85 82 84")
    # a tower arrives upside down: Marcus on the ceiling, Stella on him
    st = got["tower"]
    for f in range(50, 90):
        s_, m_ = at(st[f], 0), at(st[f], 2)
        want("tower", s_[1:5] == [73, 0, 0, 1] and m_[1:5] == [82, 0, 0, 1] and s_[6] == 2
             and st[f][44:46] == [8, 3],
             f"frame {f + 1}: Stella {s_[1:7]}, Marcus {m_[1:5]}, fused {st[f][44:46]}")
    return 4, bad


# ---------------------------------------------------------------- the run

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="a tenth of the fuzz")
    ap.add_argument("--seed", type=int, default=2026)
    a = ap.parse_args()
    build_host()
    arm = check_arm()
    build_rom()
    rom, sym = open(ROM, "rb").read(), vcs.symbols(SYM)
    scale = 10 if a.quick else 1
    rng = random.Random(a.seed)
    k = Console(rom, sym)
    p = k.p
    routes = load_routes()
    starts, points = {}, []

    # every room in the game's order, each from its start: the scripts
    # and a long fuzz from there, then its route, move by move, with a
    # point to fuzz from every few moves (gates' second rooms are reached
    # by the routes, through their gates)
    original_play = p.play

    def play(move):
        if k.live() and not p.done() and len(points_in_room) % 3 == 0:
            points.append((p.room(), p.snap()))
        points_in_room.append(move)
        return original_play(move)
    p.play = play
    seen = set()
    while True:
        room = p.room()
        if room in seen:
            break
        seen.add(room)
        start = p.snap()
        starts[room] = start
        for name, script in scripts(k.sc("CastW")).items():
            p.restore(start)
            k.begin(f"script-{name}-r{room + 1}")
            k.play(script)
        p.restore(start)
        k.begin(f"fuzz-start-r{room + 1}")
        k.play(fuzz(rng, 3000 // scale))
        p.restore(start)
        k.begin(f"route-r{room + 1}")
        points_in_room = []
        p.play_route(routes.get(str(room), []))
        k.end()
        p.next_room()
        k.end()
    points.sort(key=lambda q: q[0])
    for i, (room, snap) in enumerate(points[::1 if not a.quick else 5]):
        p.restore(snap)
        k.begin(f"fuzz-route-r{room + 1}")
        k.play(fuzz(rng, 400))
    for room, patched_, name, chars, held, fused, froot, script in PLACED:
        if not patched_:
            p.restore(starts[room])
            k.place(chars, held, fused, froot)
            k.begin(f"placed-{name}-r{room + 1}")
            k.play(script)
    cases = k.cases

    # the patched copy: room 0's box 22 and room 4's box 125 solid
    patched = bytearray(rom)
    for room, box in PATCH.items():
        patched[1 * 4096 + sym["SolidsAll"] - 0xF000 + room] = box
        patched[1 * 4096 + sym["SolidsAll"] - 0xF000 + room + 1] = 255   # its list ends there
        patched[1 * 4096 + sym["BoxBot"] - 0xF000 + box] = 200
    # (room 5's end marker is Headroom's solid, so in this copy Headroom
    # loses its ceiling; the copy is played only in the patched rooms)
    ks = Console(bytes(patched), sym)
    for room in PATCH:
        froms = [s for r, s in points if r == room] + [starts[room]]
        for snap in froms[::1 if not a.quick else 4]:
            ks.p.restore(snap)
            ks.begin(f"solids-r{room + 1}")
            ks.play(fuzz(rng, 600))
            ks.p.restore(snap)
            ks.begin(f"solids-climb-r{room + 1}")
            # hand over to each in turn, jumping and walking about under
            # and beside the box
            ks.play(sum([press("D") + S("", 2) + (press("R") + S("R", 20) + press() + S("", 30)
                                                 + press("L") + S("L", 20) + press() + S("", 30)) * 3
                         for _ in range(4)], []))
    for room, patched_, name, chars, held, fused, froot, script in PLACED:
        if patched_:
            ks.p.restore(starts[room])
            ks.place(chars, held, fused, froot)
            ks.begin(f"placed-{name}-r{room + 1}")
            ks.play(script)
    solid_cases = ks.cases

    total = 0
    for group, cs in (("the ROM", cases), ("the patched ROM", solid_cases)):
        got, _ = run_host(cs)
        bad, n = compare(cs, got)
        total += n
        if bad:
            print(f"check_rules: {group}: {bad}")
            sys.exit(1)

    # gravity: the layer around the rules (#110)
    n_rects, bad_rects = check_rects()
    n_rooms, n_back, bad_rooms = check_rooms(cases)
    n_casts, bad_casts = check_casts(cases, max(1, len(cases) // 60))     # about sixty cases, three moments, two spans
    n_plays, bad_plays = check_plays()
    for what, bad in (("rectangles", bad_rects), ("rooms", bad_rooms), ("casts", bad_casts), ("plays", bad_plays)):
        if bad:
            print("check_rules: gravity, " + what + ": " + "; ".join(bad[:3]) + (" ..." if len(bad) > 3 else ""))
            sys.exit(1)

    cov, cov_s = {}, {}
    coverage(cases, cov)
    coverage(solid_cases, cov_s)
    per_room = {}
    for c in cases:
        per_room[c["room"]] = per_room.get(c["room"], 0) + len(c["frames"])
    kinds = {}
    for c in cases + solid_cases:
        kind = c["name"].split("-r")[0].split(".")[0]
        kind = kind.split("-")[0]
        kinds[kind] = kinds.get(kind, 0) + 1
    print(f"check_rules: the port matches the ROM on all {total:,} frames of {len(cases) + len(solid_cases)} cases "
          f"({', '.join(f'{v} {k}' for k, v in sorted(kinds.items()))}), seed {a.seed}")
    print(f"  not compared: {k.unlive + ks.unlive:,} frames of a new room's hold on its homes (not ported)")
    print(f"  gravity (#110): {n_rects:,} rectangles through the four frames and back, "
          f"{n_rooms} rooms turned over (five spans) and {n_back} turned back to themselves, "
          f"{n_casts} recorded casts at the moment of a turn, {n_plays} plays across a turn: "
          f"each as it is written out again here")
    print("  frames per room: " + ", ".join(f"{r + 1}: {n:,}" for r, n in sorted(per_room.items())))
    print(f"  patched solids (rooms {', '.join(str(r + 1) for r in PATCH)}): "
          f"{sum(len(c['frames']) for c in solid_cases):,} frames")
    print("  rules seen: " + ", ".join(f"{k} {cov.get(k, 0)}" for k in NEEDED))
    print("  with solids: " + ", ".join(f"{k} {cov_s.get(k, 0)}" for k in NEEDED_SOLID)
          + f"; in the real ROM: {', '.join(f'{k} {cov.get(k, 0)}' for k in NEEDED_SOLID)}")
    if arm:
        print(f"  ARM (Thumb, -O2): {arm[0]:,} bytes of code, {arm[1]} of data, {arm[2]} of RAM; "
              f"no library helpers")
    else:
        print("  ARM: arm-none-eabi-gcc not found, so rules.c was not compiled for the ARM")
    missing = [k for k in NEEDED if not cov.get(k)] + [k for k in NEEDED_SOLID if not cov_s.get(k)]
    # Headroom's ceiling blocks in the real game (the bug #109 fixed: it
    # was never solid)
    if not cov.get("a stack bumps on a solid") and not cov.get("a stack's walk stopped by a solid"):
        missing.append("Headroom's ceiling solid in the real ROM (#109)")
    if missing:
        print("check_rules: no case made these happen: " + ", ".join(missing))
        sys.exit(1)


if __name__ == "__main__":
    main()
