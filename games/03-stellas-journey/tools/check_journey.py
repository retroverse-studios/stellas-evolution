#!/usr/bin/env python3
"""Check the game, src/journey.asm, as far as it goes.

- THE OPENING. It holds on Game 2's last picture: the view on the
  room's bottom screen, the totem's three ledges lit in their owners'
  colours, nothing of the ladder drawn, the stick dead. Then the lamps
  go out, the ladder is drawn, and the view climbs to the new homes,
  all lit. It comes down to the cast and the stick is live. Fire skips
  it.
- A CAST OF THREE. Down and fire goes round Stella, Alex and Marcus and
  never to Flicker, who is not drawn and stays in the other room.
- EVERY ROOM CAN BE FINISHED. The solver's route for each room
  (tools/solve.py finds them, tools/routes.json keeps them) is played
  in the whole cartridge, one room after another. The build fails if
  a route does not end with everyone home: run `make routes` to find
  the routes again after a room or the rules change.
- THE FINISH, as Games 1 and 2: with everyone home the lamps hold, the
  sky glows gold and fades in three steps, and nothing moves. Then the
  next room loads: the cast at its start, the room left gone grey, the
  view on the new homes and then down to the cast. After the last room
  the first comes round again.
- THE WORLD TURNED OVER (the colour switch at B&W, for now): the rules
  run the same, and the picture is the same picture top for bottom.
- A SOAK of random play: every frame 262 lines, everyone drawn right.

    python3 tools/check_journey.py ROM SYM [--quiet] [--frames N] [--seed N]
"""
import argparse
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vcs  # noqa: E402
from check_proto1 import NAMES, Checks  # noqa: E402
import picture as P  # noqa: E402
from solve import Player, load_routes  # noqa: E402

STELLA, ALEX, MARCUS, FLICKER = range(4)


class Game(Player):
    """The whole console, playing the solver's moves (tools/solve.py)."""

    def lamp(self, band):
        return self.sc("LampW", band)

    def step(self, look=False, **kw):
        super().step(look=look, **kw)

    def settle_view(self, limit=400):
        last, still = None, 0
        for _ in range(limit):
            self.step()
            v = self.r.r("ViewY")
            still = still + 1 if v == last else 0
            last = v
            if still > 20 and not self.r.r("PanT") and not self.sc("OpenW"):
                return


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("sym")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--frames", type=int, default=3000)
    ap.add_argument("--seed", type=int, default=3)
    a = ap.parse_args()
    rom, sym = open(a.rom, "rb").read(), vcs.symbols(a.sym)
    c = Checks(a.quiet)
    grey = sym["PFA_COLOR"]
    old = {STELLA: 23, ALEX: 27, MARCUS: 25}         # the totem's bands
    new = {STELLA: 9, ALEX: 13, MARCUS: 11}          # the new homes'

    print("the opening")
    g = Game(rom, sym)
    g.run(4)
    x0 = [g.x(i) for i in range(4)]
    rows, srcs = g.picture(stick="R")
    c.that("it opens on the room's bottom screen", g.r.r("ViewY") == 160, f"view {g.r.r('ViewY')}")
    lit = {ci: {rows[g.band_row(b)][x] for x in range(160) if srcs[g.band_row(b)][x] == "PF"}
           for ci, b in old.items()}
    c.that("the totem's three ledges are lit in their owners' colours",
           all(lit[ci] == {g.col[ci]} for ci in old), f"{lit}")
    y = g.band_row(26)
    c.that("the ladder is not drawn yet", not any(s_ == "PF" for s_ in srcs[y]), "band 26 has playfield")
    seen = {s_ for row in srcs for s_ in row if s_ in (0, 1)}
    g.run(30, stick="R", look=True)
    c.that("the stick is dead while it holds", [g.x(i) for i in range(4)] == x0, f"{[g.x(i) for i in range(4)]}")
    g.run(sym["OPEN_HOLD"] - 30)
    rows, srcs = g.picture()
    c.that("then the totem's lamps go out", all(g.lamp(b) == grey for b in old.values()),
           f"{[g.lamp(b) for b in old.values()]}")
    y = g.band_row(26)
    arms = {x for x in range(160) if srcs[y][x] == "PF"}
    c.that("the ladder is drawn: an arm either side of the centre",
           arms == set(range(56, 72)) | set(range(88, 104)), f"{sorted(arms)[:4]}...")
    views = []
    for _ in range(200):
        g.step(look=True)
        views.append(g.r.r("ViewY"))
        if g.sc("OpenW") == 0:
            break
    c.that("the view climbs a du a frame to the new homes",
           views[-1] == sym["PAN_TOP"] and all(a_ - b_ == 1 for a_, b_ in zip(views, views[1:])),
           f"ends at {views[-1]}")
    held = set()
    for _ in range(sym["PAN_HOLD"] - 2):
        g.step(look=True)
        held.add((g.r.r("ViewY"), tuple(g.lamp(b) for b in new.values())))
    c.that("and holds there with all three homes lit",
           held == {(sym["PAN_TOP"], tuple(g.col[ci] for ci in new))}, f"{held}")
    g.settle_view()
    v = g.r.r("ViewY")
    c.that("it comes down to the cast", g.in_view(STELLA) and v > 100, f"view {v}")
    g.run(10, stick="R", look=True)
    c.that("and the stick is live", g.x(STELLA) == x0[STELLA] + 10, f"Stella x {g.x(STELLA)}")
    c.that("every frame 262 lines, everyone drawn right", not g.timing and not g.bad,
           f"{g.timing[:2]} {g.bad[:2]}")

    g = Game(rom, sym)
    g.run(30)
    g.step(fire=True)
    g.run(3)
    c.that("fire skips it: the lamps out, the ladder drawn",
           g.sc("OpenW") == 0 and g.sc("PlainW") == 1 and all(g.lamp(b) == grey for b in old.values()),
           f"Open {g.sc('OpenW')}, Plain {g.sc('PlainW')}")
    g.settle_view()
    y0 = g.y(STELLA)
    g.run(6, stick="L")
    c.that("and the press that skipped it was not a jump", g.y(STELLA) == y0 and g.x(STELLA) == x0[STELLA] - 6,
           f"Stella x {g.x(STELLA)} y {g.y(STELLA)}")

    print("a cast of three")
    order = []
    for _ in range(6):
        g.step(stick="D", fire=True)
        g.run(2)
        order.append(g.r.r("Active"))
    c.that("down and fire goes round Stella, Alex and Marcus, never to Flicker",
           order == [ALEX, MARCUS, STELLA] * 2 and g.room() == 0, f"{order}, room {g.room()}")
    c.that("Flicker waits in the other room, undrawn", g.here() == 0b0111 and g.x(FLICKER) == 200,
           f"Here {g.here():04b}, Flicker x {g.x(FLICKER)}")

    print("room 1 can be finished")
    routes = load_routes()
    g = Game(rom, sym)
    g.start()
    start = g.r.frame
    home = g.play_route(routes.get("0", []))
    mask = g.r.r("HomeMask")
    c.that("the solver's route for room 1 ends with all three standing home", home and mask == 0b0111,
           f"HomeMask {mask:04b}; feet {[g.feet(i) for i in range(3)]}: run `make routes`")
    print(f"  ({len(routes.get('0', []))} moves, {(g.r.frame - start) / 60:.0f} seconds of play)")

    print("the finish")
    pos = [(g.x(i), g.y(i)) for i in range(3)]
    skies, lamps_ok = [], True
    for _ in range(sym["DONE_T"] + 5):
        if g.room() != 0:
            break
        rows, srcs = g.picture(stick="R", fire=True)
        skies.append(next(col for col, s_ in zip(rows[40], srcs[40]) if s_ == "BK"))
        if g.room() == 0 and len(skies) > 4:         # (lamps are redone one a frame)
            lamps_ok &= all(g.lamp(b) == g.col[ci] for ci, b in new.items())
    steps = [v for i, v in enumerate(skies) if i == 0 or v != skies[i - 1]]
    c.that("the sky glows gold and fades in three steps", steps == [0x18, 0x14, 0x12], f"{[hex(v) for v in steps]}")
    c.that(f"for {sym['DONE_T']} frames, every lamp steady", sym["DONE_T"] - 2 <= len(skies) <= sym["DONE_T"] and lamps_ok,
           f"{len(skies)} frames")
    c.that("nothing moves while it glows, whatever the stick does", g.room() == 1, f"room {g.room()}")
    start2 = [(8, 248), (32, 248), (20, 248)]        # room 2's spawns: x, feet
    c.that("then room 2: the cast at its start, Stella held",
           [(g.x(i), g.feet(i)) for i in range(3)] == start2 and g.r.r("Active") == STELLA
           and g.r.r("HomeMask") == 0, f"{[(g.x(i), g.feet(i)) for i in range(3)]}")
    c.that("room 1's lamps gone grey", all(g.lamp(b) == grey for b in new.values()),
           f"{[g.lamp(b) for b in new.values()]}")
    rows, srcs = g.picture()
    y = g.band_row(29)
    pf = {x for x in range(160) if srcs[y][x] == "PF"}
    c.that("and room 2 drawn: the pyramid's second step, 56 to 104", pf == set(range(56, 104)), f"{sorted(pf)[:3]}")
    g.next_room()                                    # to the first frame the stick is live
    c.that("in frames of 262 lines, everyone drawn right", not g.timing and not g.bad, f"{g.timing[:3]} {g.bad[:2]}")

    # the rest, room after room: each route replayed, each ending with everyone home
    while g.room() != 0:
        room, cast = g.room(), g.cast()
        gated = g.gate_to(room) != 255
        static = g.sc("PlainW") == 0xFF
        what = "two rooms joined by a gate" if gated else "the static" if static else ""
        print(f"room {room + 1} can be finished" + (f": {what}" if what else ""))
        start, back0, seen = g.r.frame, g.r.r("BackN"), []
        for mv in routes.get(str(room), []):
            if g.done():
                break
            g.play(mv)
            at = (g.room(), g.here())
            if not seen or seen[-1] != at:
                seen.append(at)
        g.settle()
        mask, want = g.r.r("HomeMask"), sum(1 << ci for ci in cast)
        c.that(f"the solver's route ends with all {len(cast)} standing home",
               g.done() and mask == want and g.here() == want,
               f"room {g.room() + 1}, HomeMask {mask:04b}, Here {g.here():04b}: run `make routes`")
        if gated:
            through = [h for rm, h in seen if rm != room]
            c.that("they went through the gate one at a time, the view going back for each",
                   g.room() == g.gate_to(room) and len(seen) >= 7 and through and through[-1] == want
                   and all(bin(y_).count("1") > bin(x_).count("1") for x_, y_ in zip(through, through[1:])),
                   f"{[(rm, format(h, '04b')) for rm, h in seen]}")
        if static:
            c.that("and nobody touched the static on the way", g.r.r("BackN") == back0,
                   f"sent back {g.r.r('BackN') - back0} times")
        c.that("in frames of 262 lines, the frames of a gate too", not g.timing, f"{g.timing[:3]}")
        print(f"  ({len(routes.get(str(room), []))} moves, {(g.r.frame - start) / 60:.0f} seconds of play)")
        g.next_room()
    c.that("after the last room's glow, room 1 again: the three on the totem, Flicker gone",
           [(g.x(i), g.feet(i)) for i in range(3)] == [(76, 184), (72, 216), (76, 200)]
           and g.cast() == [0, 1, 2] and g.x(FLICKER) == 200,
           f"room {g.room() + 1}, {[(g.x(i), g.feet(i)) for i in range(4)]}")

    print("the world turned over")
    # Two consoles, the same stick, one with the colour switch at B&W. The
    # rules must not know: the same memory, frame for frame. And the
    # picture must be the other's, top for bottom: the playfield du for
    # du, and every character a du higher (see PrepSprites).
    up, over = Game(rom, sym), Game(rom, sym)
    up.start()
    over.start()
    rng = random.Random(a.seed)
    stick, hold, differ, wrong, lengths, late, n = "", 0, None, [], set(), 0, 0
    for f in range(1200):
        if hold == 0:
            stick, hold = rng.choice(["", "L", "R", "L", "R", "D"]), rng.randrange(4, 30)
        hold -= 1
        fire = rng.random() < 0.08
        if f % 9:
            up.r.step_frame(stick=stick, fire=fire)
            over.r.step_frame(stick=stick, fire=fire, bw=True)
        else:
            n += 1
            su, so = [], []
            ru = P.render(P.frame(up.r, stick=stick, fire=fire), su)
            ro = P.render(P.frame(over.r, stick=stick, fire=fire, bw=True), so)
            for d in range(2, 93):
                yu, yo = 2 * d + 1, 2 * (95 - d) + 1                 # the playfield's line,
                for x in range(160):                                 # where no character covers it
                    if su[yu][x] not in (0, 1) and so[yo][x] not in (0, 1) and ru[yu][x] != ro[yo][x]:
                        wrong.append((f, "playfield", d, x))
                        break
                yu, yo = 2 * d + 3, 2 * (94 - d) + 3                 # the sprites' line
                sp = lambda rows, srcs, y: [c if s_ in (0, 1) else None for c, s_ in zip(rows[y], srcs[y])]
                if sp(ru, su, yu) != sp(ro, so, yo):
                    wrong.append((f, "sprites", d))
        lengths |= {up.r.lines[-1], over.r.lines[-1]}
        late = max(late, over.r.late[-1])
        rules = ("CharX", "CharY", "CharYLo", "CharVYHi", "CharVYLo", "OnGround", "CharFace", "OnHead")
        state = lambda g_: ([g_.r.r(v, i) for v in rules for i in range(4)]
                            + [g_.r.r(v) for v in ("Active", "ViewY", "Fused", "FRoot", "HomeMask", "Moved")]
                            + [g_.sc(v) for v in ("RoomW", "HereW", "OnSwW", "DoneW", "CastW")])
        if differ is None and state(up) != state(over):
            differ = f
    c.that("the rules don't know: everyone in the same place, frame for frame",
           differ is None, f"first differs at frame {differ}")
    c.that(f"the picture is the other's, top for bottom ({n} pictures)", not wrong, f"{len(wrong)}, first {wrong[:4]}")
    c.that("in frames of 262 lines, no drawn line late", lengths == {262} and late <= 75, f"{lengths}, latest {late}")

    print("bodies are solid")
    g = Game(rom, sym)
    g.start()
    g.fast = True                                    # to room 2 on the rules alone,
    g.play_route(routes.get("0", []))                # then the whole console again
    g.next_room()
    g.slow()
    g.run(2)
    g.run(30, stick="R", look=True)
    c.that("in room 2, Stella's first steps find Marcus in the way",
           g.room() == 1 and g.x(STELLA) == g.x(MARCUS) - g.width[STELLA] and g.x(MARCUS) == 20,
           f"room {g.room()}, Stella x {g.x(STELLA)}, Marcus x {g.x(MARCUS)}")
    c.that("drawn right, in frames of 262 lines", not g.bad and not g.timing[1:], f"{g.bad[:2]} {g.timing[:3]}")

    print(f"a soak of random play, {a.frames:,} frames")
    rng = random.Random(a.seed)
    g = Game(rom, sym)
    g.start()
    stick, hold = "", 0
    for f in range(a.frames):
        if hold == 0:
            stick, hold = rng.choice(["", "L", "R", "L", "R", "D"]), rng.randrange(4, 40)
        hold -= 1
        g.step(look=(f % 10 == 0), stick=stick, fire=rng.random() < 0.08)
    c.that("every frame 262 lines, no drawn line late", not g.timing, f"{len(g.timing)} bad, first {g.timing[:3]}")
    c.that("everyone drawn whole, and Flicker not at all", not g.bad and g.here() == 0b0111, f"{g.bad[:2]}")
    c.that("the stack stays clear of the variables",
           g.r.m.min_sp + 1 > sym["RamEnd"] and not g.r.m.tia_hits and not g.r.m.sc_bad_reads,
           f"lowest push ${g.r.m.min_sp + 1:02X}")
    m = g.r.m.margins
    print(f"  (VSYNC: at worst {min(m[sym['VS_TIM']])} ticks of 8 spare; vertical blank: at worst"
          f" {min(m[sym['VB_TIM']])} of 64; overscan: at worst {min(m[sym['OS_TIM']])})")

    # The heaviest frames are the static room's: four characters, and
    # Flicker's stack. The solver's route there, each way up, and then
    # random play.
    for over in (False, True):
        way = "the world turned over" if over else "the right way up"
        print(f"four characters, {way}: the static room's route, then {a.frames:,} frames of random play")
        g = Game(rom, sym)
        g.start()
        g.fast = True
        for k in ("0", "1", "2"):
            g.play_route(routes.get(k, []))
            g.next_room()
        g.slow()
        if over:
            plain = g.r.step_frame
            g.r.step_frame = lambda plain=plain, **kw: plain(bw=True, **kw)
        g.run(2)
        g.timing.clear()
        home = g.play_route(routes.get("3", []))
        m = g.r.m.margins
        for t in ("VS_TIM", "VB_TIM", "OS_TIM"):
            m[sym[t]] = []
        rng = random.Random(a.seed)
        g = Game(rom, sym) if False else g
        stick, hold = "", 0
        for f in range(a.frames):
            if g.done():                             # (the route left them home: off again)
                break
            if hold == 0:
                stick, hold = rng.choice(["", "L", "R", "L", "R", "D"]), rng.randrange(4, 40)
            hold -= 1
            g.step(stick=stick, fire=rng.random() < 0.08)
        c.that(f"the route finishes, and every frame is 262 lines, {way}", home and not g.timing,
               f"finished {home}, {len(g.timing)} bad frames, first {g.timing[:3]}")
    print(f"\n{c.n - len(c.fails)} of {c.n} checks pass")
    sys.exit(1 if c.fails else 0)


if __name__ == "__main__":
    main()
