#!/usr/bin/env python3
"""The room solver, step 1: find a way to finish each room.

It searches by playing the cartridge. There is no model of the game's
physics here to drift from the game's: every move is tried by running
the ROM's own rules (overscan's jobs, in bank 1, and bank 0's RoomJob
when they ask for a room) on the headless console, which is about fifteen times faster than a whole frame,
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

Because the moves are played by the cartridge, the solver needs no
rule of its own for heads, bodies that block, Flicker's stack or the
static: whatever the game does, it does. What it has of its own is
the guide: someone who can't get home alone (found by searching its
moves alone) counts as further away the further its help is.

DEAD ENDS (--dead): the obvious ones, where one character alone walks
or jumps somewhere and the room can't be finished any more. For each
character it finds everywhere that one can get to with nobody else
moving. Anywhere it can get back from by itself is safe. From the
rest it searches for a way back, or on to its own home, everyone
helping, and reports
the places where it finds none. (The question it asks from each is
the nearer one: can the others get this character back to safe
ground? Solving the whole room again from every doubtful place took
tens of minutes.) It does not look for dead ends that take two
characters to make.

GATES AND SWITCHES. A stage of two rooms joined by a gate has a guide
of its own (away_gated): whoever is not yet in the room with the homes
is a room and a gate away, a switch has to be held while anyone is,
and when the only ones left outside are the ones holding the gate
open, someone inside has to take over at the far switch.

LESSONS (--lessons ROOM...): a room that teaches a move should not be
finishable without it. tools/genroom.py's rooms say what they need
("needs": ["Flicker"]). For each, the same search is run with that
character never held and never moving, looking for everyone else
home. If it finds a way, the lesson can be skipped, and that is a
failure. If it finds none in its limit,
that is evidence and not proof: the search is not exhaustive.
A room whose lesson is the static itself ("static": True) is searched
with the static switched off: no way to finish should turn up.
A room can also name who must not be able to get home alone ("alone":
["Alex"]). That one is a proof, as far as it goes: everywhere the
character can get to with nobody else moving is explored, and its home
must not be among them.

A FILM (--film N): room N's route played in the whole cartridge and
saved as build/roomN.gif, to watch what the solver found.

    python3 tools/solve.py ROM SYM [--room N] [--limit N] [--quiet]
    python3 tools/solve.py ROM SYM --dead [--room N]
    python3 tools/solve.py ROM SYM --film N
    python3 tools/solve.py ROM SYM --lessons ROOM...    (the world's rooms, in order)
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
FLICKER = 3


class Player(Rooms):
    """A console that plays moves. `fast` runs only the rules."""

    def __init__(self, rom, sym):
        super().__init__(rom, sym, 0)
        real = self.r.step_frame                # every frame, however it is run,
        def step_frame(**kw):                   # skips the narration unless TELL
            self.untold()
            out = real(**kw)
            if self.telling and not self.TELL:  # and fire is let go after it, as a
                self.r.m.m[self.sym["FirePrev"]] = 0x80     # player does
            return out
        self.r.step_frame = step_frame
        self.telling, self.told = False, []
        self.fast = False
        self.frames = 0
        self._tables = {}
        if "TitleW" in sym and not getattr(self, "TITLE", False):
            self.step()                         # (the first frame sets room 1 up)
            self.step(fire=True)                # the title: fire begins the story,
            self.step()                         # and is let go

    # ---- stepping
    TELL = False                                # play the narration, not skip it

    def untold(self):
        """The narration only waits for fire, so a route skips it: the
        page is taken down as its first frame begins (decision #88), so
        that frame is the page and the next is the game. `telling` says
        the frame about to run is a page. A check that wants the whole
        narration sets TELL."""
        a = self.sym.get("StoryW")
        self.telling = (a is not None and self.r.m.sc[a & 0x7F] != 0
                        and self.r.m.sc[a & 0x7F] != self.sym.get("SCORE_PAGE"))   # (not the closing screen)
        if self.telling and self.r.m.sc[a & 0x7F] != self.sc("PageW"):
            self.told.append(self.r.m.sc[a & 0x7F])     # a page's first frame
        if self.telling and not self.TELL:
            self.r.m.sc[a & 0x7F] = 0

    def look(self, rows, srcs):
        """A page draws nobody: the characters are checked on the game's
        frames only."""
        if not self.telling:
            super().look(rows, srcs)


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
        if "FireIn" in sym:                     # as vertical blank reads the button
            m.m[sym["FireIn"]] = m.inpt4        # for the rules (#93)
        m.m[ram["FrameCtr"]] = (m.m[ram["FrameCtr"]] + 1) & 0xFF     # as VSYNC does
        if m.m[ram["PanT"]]:                    # and the camera's count of a new room's
            m.m[ram["PanT"]] -= 1               # hold on its homes, which keeps the
        m.map_bank(self.sc("RulesBankW") if "RulesBankW" in sym else 1)    # stick dead: the
                                                # same frames either way. (The rules' bank: 1 or 4, #85)
        m.pc, m.sp = sym["OverscanJobs"], 0xFD
        back = sym["OverscanBack"]
        for _ in range(200000):
            m.step()
            if m.pc == back:
                break
        else:
            sys.exit("solve: the rules never came back")
        job = self.sc("JobW") if "JobW" in sym else 0
        if job:                                 # a room to set up: bank 0's RoomJob,
            m.map_bank(0)                       # which the frame calls when the rules
            m.a, m.pc, m.sp = job, sym["RoomJob"], 0xFD     # come back
            ret = sym["MainLoop"]
            m.push((ret - 1) >> 8)
            m.push((ret - 1) & 0xFF)
            for _ in range(200000):
                m.step()
                if m.pc == ret:
                    break
            else:
                sys.exit("solve: the room was never set up")
        self.untold()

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

    def table(self, name, n):
        """A table of the rules' bank, or of bank 0 if it is one of the
        tables that are only read when a room is entered, or of bank 3 if
        it is a switch's."""
        if name not in self._tables:
            bank = 0 if name.startswith("Home") else 3 if name.startswith("Sw") or name == "DoneMask" else 1
            self._tables[name] = self.r.table(name, n, bank)       # (the switches' are bank 3's: #81)
        return self._tables[name]

    def gate_to(self, room):
        return self.table("GateTo", self.sym["NUM_ROOMS"])[room]

    def is_here(self, c):
        return self.here() >> c & 1

    def real_x(self, c):
        """Where c is, or where it stood when the view left its room."""
        return self.x(c) if self.is_here(c) else self.sc("AwayXW", c)

    def key(self):
        r = self.r
        return (r.r("Active"), self.room()) + tuple(
            (self.real_x(c), self.y(c), r.r("OnHead", c), self.is_here(c)) for c in self.cast())

    needy = ()                                  # who can't get home alone (search() sets it)

    def away(self):
        """How far the cast is from home: the search's guide. Someone who
        can't get home alone is further away the further its help is:
        Flicker, if Flicker is in the cast and it isn't riding already,
        or else the nearest friend. And a helper's own way home counts
        for little while anyone still needs help: Flicker's, or, with no
        Flicker, anyone's who could get home alone."""
        r = self.r
        cast = self.cast()
        if self.gate_to(self.room()) != 255:
            return self.away_gated()
        fused = r.r("Fused")
        waiting = [c for c in self.needy if not r.r("HomeMask") >> c & 1]
        # Static and no Flicker: it is a way back to the last lamp, so
        # someone's way home may be down into it and on from the lamp
        back = self.sc("PlainW") == 0xFF and FLICKER not in cast
        t = 0
        for c in cast:
            if r.r("HomeMask") >> c & 1:
                continue
            hy = self.sc("HomeYW", c)
            hx = (self.sc("HomeLW", c) + self.sc("HomeRW", c) - self.width[c]) // 2
            d = 40 + 2 * abs(self.y(c) - hy) + abs(self.x(c) - hx) // 2
            if back:
                via = (60 + 2 * max(0, self.sc("CorTopW") - self.feet(c))
                       + 2 * abs(self.sc("CheckYW", c) - hy) + abs(self.sc("CheckXW", c) - hx) // 2)
                d = min(d, via)
            if waiting and (c == FLICKER or (FLICKER not in cast and c not in waiting)):
                d //= 8                         # a helper's own way home can wait
            if c in waiting:
                if FLICKER in cast:
                    if not fused >> c & 1:
                        d += 60 + 2 * abs(self.feet(c) - self.feet(FLICKER)) + abs(self.x(c) - self.x(FLICKER)) // 2
                else:
                    # Help is a friend near c's home (a head to stand on,
                    # or a step) more than a friend near c. And getting c
                    # home is worth more than what it costs the helper,
                    # who may be left a long way from its own.
                    d += 300 + min(2 * abs(self.y(o) - hy) + abs(self.x(o) - hx) // 2
                                   for o in cast if o != c)
            t += d
        return t

    def away_gated(self):
        """The guide in a stage of two rooms joined by a gate. Someone not
        yet in the room with the homes is as far away as the gate and a
        room. While anyone is, a switch has to be held: if none is, the
        nearest who could hold one counts; and if the only ones left
        outside are the ones holding the gate open, someone inside has
        to take over, at the home room's own switch."""
        r, n = self.r, self.sym["NUM_ROOMS"]
        room = self.room()
        other = self.gate_to(room)
        bands = self.table("HomeBands", 4 * n)
        home = room if any(b != 255 for b in bands[room * 4:room * 4 + 4]) else other
        first = other if home == room else room
        hy, hl, hr = (self.table(t, 4 * n) for t in ("HomeYs", "HomeLs", "HomeRs"))
        side = self.table("GateSide", n)
        sw_top, sw_l, sw_r, sw_f = (self.table(t, n) for t in ("SwTop", "SwL", "SwR", "SwFlick"))
        cast = self.cast()
        where = {c: room if self.is_here(c) else other for c in cast}
        onsw = self.sc("OnSwW")

        def to_switch(c, rm):
            if sw_f[rm] and c != FLICKER:
                return None
            mid = (sw_l[rm] + sw_r[rm] - self.width[c]) // 2
            return 2 * abs(self.feet(c) - sw_top[rm]) + abs(self.real_x(c) - mid) // 2

        # who has a home: everyone, but in the last stage, where Flicker
        # holds the door and stays (decision #82)
        need = [c for c in cast if bands[home * 4 + c] != 255]
        outside = [c for c in need if where[c] != home]
        t = 0
        for c in need:
            x = self.real_x(c)
            if where[c] == home:
                i = home * 4 + c
                at = self.y(c) == hy[i] and x < hr[i] and x + self.width[c] > hl[i]
                d = 0 if at else 40 + 2 * abs(self.y(c) - hy[i]) + abs(x - (hl[i] + hr[i] - self.width[c]) // 2) // 2
                if outside and to_switch(c, home) is not None:
                    d //= 8                     # (it may be needed at the switch first)
            else:
                edge = 156 - self.width[c] if side[first] else 4
                d = 400 + abs(x - edge) + 2 * abs(self.feet(c) - 248)
            t += d
        if outside:
            held_out = [c for c in outside if onsw >> c & 1]
            held_in = [c for c in cast if where[c] == home and onsw >> c & 1]
            if not onsw:
                t += 60 + min(d for d in [to_switch(c, where[c]) for c in cast] if d is not None)
            elif not held_in and len(held_out) == len(outside):
                ds = [to_switch(c, home) for c in cast if where[c] == home]
                t += 60 + min([d for d in ds if d is not None], default=400)
        return t

    def solo_top(self, c, limit=300):
        """The highest c's feet get with nobody else moving: a search of
        c's own moves from here. (The others stand where they are, and
        c may use them as steps.)"""
        return self.solo(c, limit)[0]

    def solo(self, c, limit=300):
        """(the highest c's feet get, whether it stood home, whether
        everywhere it can get to was looked at), nobody else moving."""
        start = self.snap()
        if not self.play(f"take {NAMES[c]}"):
            self.restore(start)
            return self.feet(c), False, False
        best, home = self.feet(c), bool(self.r.r("HomeMask") >> c & 1)
        seen, todo = {(self.x(c), self.y(c))}, [self.snap()]
        while todo and len(seen) < limit:
            snap = todo.pop()
            for mv in MOVES:
                self.restore(snap)
                if not self.play(mv):
                    continue
                home |= bool(self.r.r("HomeMask") >> c & 1)
                if self.done():
                    continue
                k = (self.x(c), self.y(c))
                if k in seen or self.r.r("BackN") != snap[0][self.r.ram["BackN"] - 0x80]:
                    continue                    # (sent back by the static: not a place reached)
                seen.add(k)
                best = min(best, self.feet(c))
                todo.append(self.snap())
        self.restore(start)
        return best, home, not todo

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
        if what == "wait":                      # one frame: who nobody holds moves every
            self.tick()                         # other frame, so a route can need the other one
            return True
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


def search(p, limit, quiet, goal=None, guide=None, without=None):
    """Best-first from the console's state now. The route, or None.
    Without a goal and a guide of its own, it looks for the room
    finished, guided by how far everyone is from home. `without` is a
    character who is never held and so never moves: then the goal is
    everyone ELSE home (it could not get home itself)."""
    start = p.snap()
    if without is not None:
        rest = sum(1 << c for c in p.cast() if c != without)
        goal = lambda: p.r.r("HomeMask") & rest == rest
        guide = p.away
        p.needy = ()
    if goal is None:
        goal, guide = p.done, p.away
        p.needy = ()
        if p.gate_to(p.room()) == 255:          # (a gated stage has its own guide)
            # who can't get home alone: its home is higher than it can
            # climb, or it has been everywhere it can go and its home was
            # not one of them (a home under an overhang, say)
            solo = {c: p.solo(c) for c in p.cast()}
            p.needy = tuple(c for c in p.cast() if p.sc("HomeYW", c) + p.height[c] < solo[c][0]
                            or (solo[c][2] and not solo[c][1]))
        if not quiet and p.needy:
            print("  can't get home alone: " + ", ".join(NAMES[c] for c in p.needy))
    if goal():
        return []
    # with Flicker in a room of static, its stack is the way through, and
    # a route that sends someone back is not the room's lesson: the
    # cartridge check would fail it, so don't look there
    clean = p.sc("PlainW") == 0xFF and FLICKER in p.cast()
    seen = {p.key()}
    heap = [(guide(), 0, 0, start, [])]
    n, tick, t0 = 0, 0, time.time()
    while heap and n < limit:
        _, _, g, snap, route = heapq.heappop(heap)
        n += 1
        p.restore(snap)
        active = p.r.r("Active")
        moves = ([] if active == without else MOVES) + [
            f"take {NAMES[c]}" for c in p.cast() if c not in (active, without)]
        for mv in moves:
            p.restore(snap)
            back = p.r.r("BackN")
            if not p.play(mv) or clean and p.r.r("BackN") != back:
                continue
            if goal():
                if not quiet:
                    print(f"  found in {n:,} states, {time.time() - t0:.0f} s")
                return route + [mv]
            k = p.key()
            if k in seen:
                continue
            seen.add(k)
            tick += 1
            # a take costs nothing: it changes nobody's place
            heapq.heappush(heap, (guide() + 4 * (g + 1), tick, g + (0 if mv.startswith("take") else 1),
                                  p.snap(), route + [mv]))
        if not quiet and n % 200 == 0:
            print(f"  ... {n:,} states, {len(seen):,} seen, nearest {heap[0][0] if heap else '-'}")
    return None


def solo_places(p, c, limit=4000):
    """Everywhere c gets to with nobody else moving: {place: (snapshot,
    moves to it)}, the moves between places, and the place it starts.
    A place is c's (x, y, whose head)."""
    place = lambda: (p.x(c), p.y(c), p.r.r("OnHead", c))
    first = [] if p.r.r("Active") == c else [f"take {NAMES[c]}"]
    if first and not p.play(first[0]):
        return {}, {}, None
    home = place()
    found = {home: (p.snap(), first)}
    edges = {home: set()}
    todo = [home]
    while todo and len(found) < limit:
        at = todo.pop(0)
        snap, route = found[at]
        for mv in MOVES:
            p.restore(snap)
            if not p.play(mv) or p.done():
                continue
            to = place()
            edges[at].add((to, mv))
            if to not in found:
                found[to] = (p.snap(), route + [mv])
                edges[to] = set()
                todo.append(to)
    return found, edges, home


def dead_ends(p, limit, quiet):
    """The obvious dead ends from the console's state now: [(who, where,
    the moves that get there)]."""
    start = p.snap()
    out = []
    for c in p.cast():
        p.restore(start)
        found, edges, home = solo_places(p, c)
        if not found:
            continue
        # safe: where it starts, anywhere on the same footing a walk away,
        # and anywhere it can get back to those from by itself
        safe = {home}
        grew = True
        while grew:
            grew = False
            for a_, outs in edges.items():
                for b_, mv in outs:
                    walk = mv.startswith("walk") and a_[1:] == b_[1:]
                    if (a_ in safe and walk and b_ not in safe) or (b_ in safe and a_ not in safe):
                        safe.add(b_ if a_ in safe else a_)
                        grew = True
        doubt = [q for q in found if q not in safe]
        groups = {}                             # one of each height: the first found
        for q in doubt:
            groups.setdefault((q[1], q[2]), q)
        if not quiet:
            print(f"  {NAMES[c]}: {len(found)} places alone, {len(doubt)} it can't get back from"
                  f" ({len(groups)} to try with help)", flush=True)
        hx, hy = home[0], home[1]
        gy = p.sc("HomeYW", c)                  # its own home, the other way out
        gx = (p.sc("HomeLW", c) + p.sc("HomeRW", c) - p.width[c]) // 2
        place = lambda: (p.x(c), p.y(c), p.r.r("OnHead", c))

        def guide():                            # how far c is from where it began or from
            d = min(2 * abs(p.y(c) - hy) + abs(p.x(c) - hx) // 2,     # its home, and from
                    2 * abs(p.y(c) - gy) + abs(p.x(c) - gx) // 2)     # whoever might lift it
            cast = p.cast()
            if FLICKER in cast and c != FLICKER:
                if not p.r.r("Fused") >> c & 1:
                    d += 2 * abs(p.feet(c) - p.feet(FLICKER)) + abs(p.x(c) - p.x(FLICKER)) // 2
            elif len(cast) > 1:
                d += min(2 * abs(p.feet(c) - p.y(o)) + abs(p.x(c) - p.x(o)) // 2 for o in cast if o != c)
            return d

        for q in groups.values():
            snap, route = found[q]
            p.restore(snap)
            # with everyone helping: can c be got back to safe ground, or home, or
            # the room finished?
            way_out = lambda: place() in safe or p.r.r("HomeMask") >> c & 1 or p.done()
            if search(p, limit, True, goal=way_out, guide=guide) is None:
                out.append((c, q, route))
    p.restore(start)
    return out


def film(p, route, path, every=3):
    """Play a route on the whole console and save it as a GIF: one
    picture for every `every` frames, each two frames merged, as the
    eye merges characters that take turns on a sprite."""
    import picture as P
    from PIL import Image
    frames, hold, n = [], [], [0]
    step = p.step

    def filmed(look=False, **kw):
        n[0] += 1
        if n[0] % every in (0, 1):
            rows = P.render(P.frame(p.r, **kw))
            hold.append(rows)
            if len(hold) == 2:
                a_, b_ = hold
                rows = [[y if (x is None or not x >> 4) and y is not None and y >> 4 else x
                         for x, y in zip(la, lb)] for la, lb in zip(a_, b_)]
                img = Image.new("RGB", (160, len(rows)))
                img.putdata([P.rgb(v) if v is not None else (0, 0, 0) for row in rows for v in row[:160]])
                frames.append(img.resize((320, len(rows) * 2 * 2 // 2), Image.NEAREST))
                hold.clear()
        else:
            step(look=look, **kw)

    p.step = filmed
    ok = p.play_route(route)
    for _ in range(p.sym["DONE_T"]):
        p.tick()
    p.step = step
    os.makedirs(os.path.dirname(path), exist_ok=True)
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=1000 * every // 60, loop=0)
    return ok, len(frames)


def load_routes(path=ROUTES):
    return json.load(open(path)) if os.path.exists(path) else {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("sym")
    ap.add_argument("--room", type=int, help="solve only this room (0 is the first); the rest keep their routes")
    ap.add_argument("--limit", type=int, default=6000, help="states to try before giving up")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--routes", default=ROUTES, help="the file of routes (tools/routes.json)")
    ap.add_argument("--dead", action="store_true", help="look for the obvious dead ends, using the routes kept")
    ap.add_argument("--film", type=int, metavar="N", help="save room N's route as build/roomN.gif (1 is the first)")
    ap.add_argument("--lessons", nargs="+", metavar="ROOM",
                    help="the world's rooms by name, in order: try each room without what it says it needs")
    a = ap.parse_args()
    rom, sym = open(a.rom, "rb").read(), vcs.symbols(a.sym)
    routes = load_routes(a.routes)
    p = Player(rom, sym)
    p.start()
    p.fast = True
    if a.film is not None:
        while p.room() != a.film - 1:          # stage by stage: a gate's second room has no route
            room = p.room()
            if room > a.film - 1 or not p.play_route(routes.get(str(room), [])):
                sys.exit(f"solve: room {a.film} does not start a stage, or room {room + 1} has no route")
            p.next_room()
        p.slow()
        path = os.path.join(os.path.dirname(os.path.abspath(a.rom)), f"room{a.film}.gif")
        ok, n = film(p, routes.get(str(a.film - 1), []), path)
        print(f"room {a.film}: {n} pictures in {os.path.relpath(path)}" + ("" if ok else " (THE ROUTE DID NOT FINISH)"))
        sys.exit(0 if ok else 1)
    if a.lessons:
        import genroom
        bad, room = 0, 0
        while True:
            for who in genroom.ROOMS[a.lessons[room]].get("alone", []):
                c = NAMES.index(who)
                print(f"room {room + 1}: can {who} get home alone?", flush=True)
                start = p.snap()
                found, _, _ = solo_places(p, c)
                p.restore(start)
                hy, hl, hr = p.sc("HomeYW", c), p.sc("HomeLW", c), p.sc("HomeRW", c)
                home = [q for q in found if q[1] == hy and q[2] >= 4 and q[0] < hr and q[0] + p.width[c] > hl]
                if home:
                    bad += 1
                    print(f"  YES, and it should not: {', '.join(found[home[0]][1])}")
                else:
                    print(f"  no: not from any of the {len(found):,} places it can get to with nobody else moving")
            for who in genroom.ROOMS[a.lessons[room]].get("needs", []):
                print(f"room {room + 1}: looking for a way to finish without {who}", flush=True)
                start = p.snap()
                route = search(p, min(a.limit, 1500), True, without=NAMES.index(who))
                p.restore(start)
                if route is None:
                    print(f"  none found in {min(a.limit, 1500):,} states")
                else:
                    bad += 1
                    print(f"  THE LESSON CAN BE SKIPPED: {', '.join(route)}")
            if genroom.ROOMS[a.lessons[room]].get("static"):
                print(f"room {room + 1}: looking for a way to finish with the static switched off", flush=True)
                start = p.snap()
                p.r.m.sc[p.sym["CorTopW"] & 0x7F] = 255     # a box nothing touches, as a room
                p.r.m.sc[p.sym["CorBotW"] & 0x7F] = 0       # without static has
                route = search(p, min(a.limit, 1500), True)
                p.restore(start)
                if route is None:
                    print(f"  none found in {min(a.limit, 1500):,} states")
                else:
                    bad += 1
                    print(f"  THE LESSON CAN BE SKIPPED: {', '.join(route)}")
            if not p.play_route(routes.get(str(room), [])):
                sys.exit(f"solve: room {room + 1} has no route that finishes it: run `make routes`")
            p.next_room()
            if p.room() <= room:
                break
            room = p.room()
        sys.exit(1 if bad else 0)
    if a.dead:
        bad = 0
        room = 0
        while True:
            if a.room is None or room == a.room:
                print(f"room {room + 1}: looking for dead ends")
                ends = dead_ends(p, min(a.limit, 250), a.quiet)
                for c, (x, y, on), route in ends:
                    bad += 1
                    where = f"on {NAMES[on]}'s head" if on < 4 else f"feet at {y + p.height[c]}"
                    print(f"  DEAD END? {NAMES[c]} at x {x}, {where}: nobody can get it back from there.")
                    print(f"    to get there: {', '.join(route)}")
                if not ends:
                    print("  none found")
            if not p.play_route(routes.get(str(room), [])):
                sys.exit(f"solve: room {room + 1} has no route that finishes it: run `make routes`")
            p.next_room()
            if p.room() <= room:
                break
            room = p.room()
        sys.exit(1 if bad else 0)
    ok = True
    room = 0
    while True:
        name = f"room {room + 1}"
        if a.room is not None and room != a.room:
            if p.play_route(routes.get(str(room), [])):
                pass
            elif room > a.room:                 # a later room without a route yet:
                print(f"({name} has no route yet)")    # what was found is kept
                break
            else:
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
        if p.room() <= room:                    # round to the first room again
            break
        room = p.room()
    if ok:
        json.dump(routes, open(a.routes, "w"), indent=1)
        print(f"routes written to {os.path.relpath(a.routes)}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
