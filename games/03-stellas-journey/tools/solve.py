#!/usr/bin/env python3
"""The room solver, step 1: find a way to finish each room.

It searches by playing the cartridge. There is no model of the game's
physics here to drift from the game's: every move is tried by running
the ROM's own rules (overscan's jobs, in bank 1) on the headless
console, which is about fifteen times faster than a whole frame,
because nothing is drawn. Nothing the rules read is made by the
drawing (the view, the squash and the sprites are the drawing's own).

A state is the cartridge's memory with everyone at rest. A move is one
of a few things a player does, played frame by frame until everyone
is at rest again:

    take WHO            down and fire, until WHO is held
    walk L | R          to the next multiple of 8 pixels, a wall, a
                        friend, or off an edge
    jump                straight up
    jump L8 | R8        leaning that way for the first 8 frames
    jump L | R          leaning all the way

The search is best-first on how far everyone is from home, and stops
when the cartridge itself says the room is finished (everyone home at
once, decision #26). The route it finds is a list of those moves.
tools/routes.json keeps one for each room, and tools/check_journey.py
plays them in the whole cartridge, drawing and all, on every `make`:
that replay is the proof that the room can be finished.

Step 1 knows walking, jumping, heads and bodies that block, which is
everything a cast of three can do. Not yet: Flicker's stack, the
static, switches and gates, and proofs that something CAN'T be done.

    python3 tools/solve.py ROM SYM [--room N] [--limit N] [--quiet]
"""
import argparse
import heapq
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vcs  # noqa: E402
from check_proto1 import NAMES  # noqa: E402
from check_proto4 import Rooms  # noqa: E402

ROUTES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "routes.json")
MOVES = ["walk L", "walk R", "jump", "jump L8", "jump R8", "jump L", "jump R"]


class Player(Rooms):
    """A console that plays moves. `fast` runs only the rules."""

    def __init__(self, rom, sym):
        super().__init__(rom, sym, 0)
        self.fast = False
        self.frames = 0

    # ---- stepping
    def tick(self, stick="", fire=False):
        self.frames += 1
        if not self.fast:
            self.step(stick=stick, fire=fire)
            return
        m, sym = self.r.m, self.sym
        m.swcha = 0xFF
        for k in stick:
            m.swcha &= ~vcs.STICK0[k] & 0xFF
        m.inpt4 = 0 if fire else 0x80
        ram = self.r.ram
        m.m[ram["FrameCtr"]] = (m.m[ram["FrameCtr"]] + 1) & 0xFF     # as VSYNC does
        if m.m[ram["PanT"]]:                    # and the camera's count of a new room's
            m.m[ram["PanT"]] -= 1               # hold on its homes, which keeps the
        m.map_bank(1)                           # stick dead: the same frames either way
        m.pc, m.sp = sym["OverscanJobs"], 0xFD
        back = sym["OverscanBack"]
        for _ in range(200000):
            m.step()
            if m.pc == back:
                break
        else:
            sys.exit("solve: the rules never came back")

    def start(self):
        """Skip the opening, on the whole console, to the first frame the
        stick is live. The solver and the replay both begin here, so a
        route is played from the frame it was found from."""
        self.step(fire=True)
        self.step(fire=True)
        for _ in range(600):
            self.step()
            if not self.r.r("PanT") and not self.sc("OpenW"):
                return
        sys.exit("solve: the opening never ended")

    def slow(self):
        """Back from the rules alone to the whole console, at a frame's start."""
        m = self.r.m
        m.map_bank(0)
        m.pc, m.sp = self.sym["MainLoop"], 0xFF
        self.fast = False

    def snap(self):
        m = self.r.m
        return bytes(m.m[0x80:0x100]), bytes(m.sc), self.frames

    def restore(self, s):
        m = self.r.m
        m.m[0x80:0x100] = s[0]
        m.sc[:] = s[1]
        self.frames = s[2]

    # ---- what is there
    def cast(self):
        return [ci for ci in range(4) if self.sc("CastW") >> ci & 1]

    def done(self):
        return self.sc("DoneW") > 0

    def feet(self, ci):
        return self.y(ci) + self.height[ci]

    def key(self):
        r = self.r
        return (r.r("Active"),) + tuple((self.x(c), self.y(c), r.r("OnHead", c)) for c in self.cast())

    def away(self):
        """How far the cast is from home: the search's guide."""
        t = 0
        for c in self.cast():
            if self.r.r("HomeMask") >> c & 1:
                continue
            hy = self.sc("HomeYW", c)
            hx = (self.sc("HomeLW", c) + self.sc("HomeRW", c) - self.width[c]) // 2
            t += 40 + 2 * abs(self.y(c) - hy) + abs(self.x(c) - hx) // 2
        return t

    # ---- moves
    def settle(self):
        last, still = None, 0
        for _ in range(200):
            if self.done():
                return
            now = tuple((self.x(c), self.y(c), self.r.r("OnGround", c)) for c in self.cast())
            still = still + 1 if now == last and all(g for _, _, g in now) else 0
            if still >= 4:                      # four frames: every lamp looked at
                return
            last = now
            self.tick()

    def play(self, move):
        """Play one move. False if it can't be made from here."""
        r = self.r
        a = r.r("Active")
        what, _, arg = move.partition(" ")
        if what == "take":
            want = NAMES.index(arg)
            for _ in range(6):
                if r.r("Active") == want:
                    return True
                self.tick("D", True)
                self.tick()
                self.tick()
            return r.r("Active") == want
        if what == "walk":
            x0 = self.x(a)
            goal = (x0 // 8 + 1) * 8 if arg == "R" else ((x0 - 1) // 8) * 8
            stuck = 0
            for _ in range(40):
                was = self.x(a)
                self.tick(arg)
                x = self.x(a)
                stuck = stuck + 1 if x == was else 0
                if stuck >= 2 or not r.r("OnGround", a) or (x >= goal if arg == "R" else x <= goal):
                    break
            self.settle()
            return self.x(a) != x0
        if what == "jump":
            if not r.r("OnGround", a):
                return False
            lean = 8 if arg.endswith("8") else 999
            stick = arg[:1]
            self.tick()                         # fire let go
            self.tick(stick, True)
            for k in range(120):
                self.tick(stick if k < lean - 1 else "")
                if r.r("OnGround", a):
                    break
            self.settle()
            return True
        sys.exit(f"solve: no such move as {move!r}")

    def play_route(self, route):
        for mv in route:
            if self.done():
                break
            self.play(mv)
        self.settle()
        return self.done()

    def next_room(self):
        """Through the glow to the first frame of the next room that the
        stick is live."""
        room = self.room()
        for _ in range(self.sym["DONE_T"] + 40):
            if self.room() != room and not self.done():
                break
            self.tick()
        for _ in range(600):
            if not self.r.r("PanT"):
                return
            self.tick()


def search(p, limit, quiet):
    """Best-first from the console's state now. The route, or None."""
    start = p.snap()
    seen = {p.key()}
    heap = [(p.away(), 0, 0, start, [])]
    n, tick, t0 = 0, 0, time.time()
    while heap and n < limit:
        _, _, g, snap, route = heapq.heappop(heap)
        n += 1
        p.restore(snap)
        active = p.r.r("Active")
        moves = MOVES + [f"take {NAMES[c]}" for c in p.cast() if c != active]
        for mv in moves:
            p.restore(snap)
            if not p.play(mv):
                continue
            if p.done():
                if not quiet:
                    print(f"  found in {n:,} states, {time.time() - t0:.0f} s")
                return route + [mv]
            k = p.key()
            if k in seen:
                continue
            seen.add(k)
            tick += 1
            # a take costs nothing: it changes nobody's place
            heapq.heappush(heap, (p.away() + 4 * (g + 1), tick, g + (0 if mv.startswith("take") else 1),
                                  p.snap(), route + [mv]))
        if not quiet and n % 200 == 0:
            print(f"  ... {n:,} states, {len(seen):,} seen, nearest {heap[0][0] if heap else '-'}")
    return None


def load_routes():
    return json.load(open(ROUTES)) if os.path.exists(ROUTES) else {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("sym")
    ap.add_argument("--room", type=int, help="solve only this room (0 is the first); the rest keep their routes")
    ap.add_argument("--limit", type=int, default=6000, help="states to try before giving up")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()
    rom, sym = open(a.rom, "rb").read(), vcs.symbols(a.sym)
    routes = load_routes()
    p = Player(rom, sym)
    p.start()
    p.fast = True
    ok = True
    for room in range(sym["NUM_ROOMS"]):
        name = f"room {room + 1}"
        if a.room is not None and room != a.room:
            if not p.play_route(routes.get(str(room), [])):
                sys.exit(f"solve: {name} has no route that finishes it, so the next can't be reached: solve it first")
        else:
            print(f"{name}: searching")
            start = p.snap()
            route = search(p, a.limit, a.quiet)
            if route is None:
                print(f"{name}: NO ROUTE FOUND in {a.limit:,} states")
                ok = False
                break
            p.restore(start)
            f0 = p.frames
            assert p.play_route(route), "the route found does not replay"
            routes[str(room)] = route
            print(f"{name}: {len(route)} moves, {(p.frames - f0) / 60:.0f} seconds of play")
            if not a.quiet:
                print("  " + ", ".join(route))
        p.next_room()
    if ok:
        json.dump(routes, open(ROUTES, "w"), indent=1)
        print(f"routes written to {os.path.relpath(ROUTES)}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
