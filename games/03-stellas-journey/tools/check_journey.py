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
- THE TITLE, THE ENDLESS GAME AND THE SCORE (decision #76), and the
  story played again with the world turned over.
- THE WORLD TURNED OVER: the rules run the same, and the picture is the
  same picture top for bottom.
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
COL_TEXT = 0x0E


def specks(r):
    """The closing screen's frame: where its gold is, and its sliver's
    (rows and x of hue A)."""
    rows = P.render(P.frame(r))
    gold = {(x, y) for y, row in enumerate(rows) for x, col in enumerate(row) if col == 0x1C}
    hue_a = [(x, y) for y, row in enumerate(rows) for x, col in enumerate(row) if col is not None and col >> 4 == 0xA]
    return gold, hue_a


def digits(r):
    """The score's frame: (rows with white in them, the x of its white,
    the background's colours)."""
    rows = P.render(P.frame(r))
    ys = [y for y, row in enumerate(rows) if 0x0E in row]
    xs = sorted({x for row in rows for x, col in enumerate(row) if col == 0x0E})
    return ys, xs, {col for row in rows for col in row if col != 0x0E}


class Game(Player):
    """The whole console, playing the solver's moves (tools/solve.py)."""

    def lamp(self, band):
        return self.sc("LampW", band)

    def step(self, look=False, **kw):
        super().step(look=look, **kw)

    def poke(self, name, v, i=0):
        self.r.m.sc[(self.sym[name] & 0x7F) + i] = v

    def in_score(self):
        return self.sc("StoryW") == self.sym["SCORE_PAGE"]

    def sky(self, **kw):
        """A frame's background colours (no check of who is drawn)."""
        srcs = []
        rows = P.render(P.frame(self.r, **kw), srcs)
        return {col for row, src in zip(rows, srcs) for col, s_ in zip(row, src) if s_ == "BK"}

    def turn(self):
        """The world turned over, as the story does after its last room."""
        self.r.m.sc[self.sym["FlipW"] & 0x7F] = 0x1F

    def settle_view(self, limit=400):
        last, still = None, 0
        for _ in range(limit):
            self.step()
            v = self.r.r("ViewY")
            still = still + 1 if v == last else 0
            last = v
            if still > 20 and not self.r.r("PanT") and not self.sc("OpenW"):
                return


class Title(Game):
    TITLE = True                                 # nothing presses fire: it stays on the title


class Teller(Title):
    TELL = True                                  # the narration is played, not skipped


def alex(t):
    """The title's frame: where Alex's colour is on the horizon (with
    two players he stands there)."""
    rows = P.render(P.frame(t.r))
    return {(x, y) for y in range(173, 192) for x, col in enumerate(rows[y]) if col == 0xCE}


def box(pts):
    """(left, right, top, bottom) of some (x, y), or None."""
    return (min(x for x, _ in pts), max(x for x, _ in pts), min(y for _, y in pts), max(y for _, y in pts)) if pts else None


def text_rows(rows):
    """A page's frame: the screen rows with its white in them, and
    every colour on it."""
    lit = [y for y, row in enumerate(rows) if COL_TEXT in row]
    return lit, {col for row in rows for col in row}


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
    page = lambda lo, hi: sym[lo] >> 8 == (sym[hi] if isinstance(hi, str) else sym[lo] + hi) >> 8
    c.that("the score's digits and the closing screen's specks each in one page (a crossing costs a cycle)",
           page("DigitFont", 76) and page("Noise", "NoiseLast"),
           f"DigitFont ${sym['DigitFont']:04X}, Noise ${sym['Noise']:04X}..${sym['NoiseLast']:04X}")
    grey = sym["PFA_COLOR"]
    old = {STELLA: 23, ALEX: 27, MARCUS: 25}         # the totem's bands
    new = {STELLA: 9, ALEX: 13, MARCUS: 11}          # the new homes'

    ember = sym["EMBER"]
    print("the title")
    t = Title(rom, sym)
    t.run(4)
    x0 = [t.x(i) for i in range(4)]
    t.run(300, stick="R")
    c.that("behind it the opening's first picture is held: five seconds on, still there, the stick dead",
           t.sc("TitleW") == 1 and t.sc("OpenW") == 1 and t.r.r("ViewY") == 160 and [t.x(i) for i in range(4)] == x0,
           f"Title {t.sc('TitleW')}, Open {t.sc('OpenW')}, view {t.r.r('ViewY')}")
    srcs = []
    rows = P.render(P.frame(t.r), srcs)
    pf = lambda y: [(x, col) for x, (col, s_) in enumerate(zip(rows[y], srcs[y])) if s_ == "PF"]
    mark = [y for y in range(155) if pf(y)]
    ramp = [sorted({col for _, col in pf(y)}) for y in range(41, 153, 16)]
    xs = [x for y in mark for x, _ in pf(y)]
    c.that("the title has the series' mark, as Games 1 and 2 have it: STELLA, 7 rows of 16 lines in the grey ramp",
           mark == list(range(41, 153)) and ramp == [[8], [10], [12], [14], [12], [10], [8]] and (min(xs), max(xs)) == (8, 147),
           f"rows {mark[:1]}..{mark[-1:]}, ramp {ramp}, x {min(xs, default=0)}..{max(xs, default=0)}")
    word = [y for y in range(155, 192) if pf(y)]
    white = {col for y in word for _, col in pf(y)}
    wx = [x for y in word for x, _ in pf(y)]
    stella = [(x, y, col) for y in range(155, 192) for x, (col, s_) in enumerate(zip(rows[y], srcs[y])) if s_ == 0]
    c.that("JOURNEY beneath it, small and white and centred, and Stella standing under it",
           word == list(range(161, 171)) and white == {sym["COL_TEXT"]} and abs(min(wx) + max(wx) - 159) <= 4
           and {y for _, y, _ in stella} == set(range(177, 189)) and {col for _, _, col in stella} == {0x38}
           and (min(x for x, _, _ in stella), max(x for x, _, _ in stella)) == (66, 73) and not alex(t),
           f"Stella x {min((x for x, _, _ in stella), default=0)}, word rows {word[:1]}..{word[-1:]} {sorted(white)}, x {min(wx, default=0)}..{max(wx, default=0)}, "
           f"Stella rows {sorted({y for _, y, _ in stella})[:1]}")
    c.that("its sky the summit's: black, a dark band behind the mark, the horizon's grey", t.sky() == {0, 2, 8},
           f"{sorted(t.sky())}")
    c.that("the title's tables in one page (a crossing costs a cycle)",
           page("TitleData", sym["TitleDataEnd"] - 1 - sym["TitleData"]), f"${sym['TitleData']:04X}")
    t.r.step_frame(select=True)
    t.r.step_frame(select=True)
    c.that("SELECT: two players, and Alex stands beside Stella, as on Game 2's title (held, it changes once)",
           t.sc("ModeW") == 0x40 and box(alex(t)) == (79, 94, 185, 188) and ember not in t.sky(),
           f"Mode {t.sc('ModeW'):02X}, Alex {box(alex(t))}")
    t.r.step_frame()
    games = []
    for _ in range(3):
        t.r.step_frame(select=True)
        t.r.step_frame()
        games.append((t.sc("ModeW"), bool(alex(t)), t.sky() == {ember}))
    c.that("SELECT again: the endless game, the sky ember; again, with two; again, the story",
           games == [(0x80, False, True), (0xC0, True, True), (0, False, False)], f"{games}")
    for _ in range(2):
        t.r.step_frame(select=True)
        t.r.step_frame()
    lines = list(t.r.lines[3:])
    t.r.step_frame(reset=True)                       # (RESET's own frame is cut short, as a
    t.r.step_frame()                                 # power-on's is: not counted)
    del t.r.lines[:]
    t.r.step_frame()
    c.that("console RESET keeps the choice: the endless game's title again",
           t.sc("ModeW") == 0x80 and t.sc("TitleW") == 1 and t.sky() == {ember}, f"Mode {t.sc('ModeW'):02X}")
    c.that("in frames of 262 lines", set(lines) == {262}, f"{sorted(set(lines))}")

    print("the endless game")
    stage_rooms = t.r.table("StageRooms", sym["NUM_STAGES"])
    stage_clock = t.r.table("StageClock", sym["NUM_STAGES"])
    t.r.step_frame(fire=True)
    t.r.step_frame()
    c.that("fire: a stage straight away, no opening, 45 seconds on its clock, the totem's lamps out",
           t.sc("TitleW") == 0 and t.sc("OpenW") == 0 and t.room() in stage_rooms and t.sc("ClockW") == sym["START_CLOCK"]
           and all(t.lamp(b) == grey for b in old.values()) and ember not in t.sky(),
           f"Title {t.sc('TitleW')}, Open {t.sc('OpenW')}, room {t.room() + 1}, clock {t.sc('ClockW')}")
    dealt, clocks, ways, counts = [t.room()], [t.sc("ClockW")], [t.sc("FlipW")], [t.sc("ModeW") & 0x3F]
    rng = random.Random(a.seed)
    for n in range(1, 31):
        for _ in range(600):                         # to the stick live, and a while more: the
            t.r.step_frame()                         # dice is the frame it is finished on
            if not t.r.r("PanT"):
                break
        for _ in range(rng.randrange(1, 90)):
            t.r.step_frame()
        t.poke("DoneW", 2)                           # everyone home, and the glow nearly over
        for _ in range(4):
            t.r.step_frame()
        dealt.append(t.room())
        clocks.append(t.sc("ClockW"))
        ways.append(t.sc("FlipW"))
        counts.append(t.sc("ModeW") & 0x3F)
    want = [max(sym["START_CLOCK"] - sym["CLOCK_LESS"] * n, stage_clock[stage_rooms.index(rm)])
            for n, rm in enumerate(dealt) if rm in stage_rooms]
    c.that("each stage finished deals another: always a stage's first room, never the same twice running",
           all(rm in stage_rooms for rm in dealt) and all(x != y for x, y in zip(dealt, dealt[1:])),
           f"{[rm + 1 for rm in dealt]}")
    c.that("from all of them, either way up", set(dealt) == set(stage_rooms) and set(ways) == {0, 0x1F}
           and min(ways.count(0), ways.count(0x1F)) >= 6,
           f"{len(set(dealt))} of {len(stage_rooms)} stages; {ways.count(0)} upright, {ways.count(0x1F)} turned over")
    c.that("each clock: 45 seconds, two fewer a stage, never fewer than the stage's own least",
           clocks == want, f"{clocks} for rooms {[rm + 1 for rm in dealt]}, want {want}")
    c.that("and the stages finished are counted", counts == list(range(31)), f"{counts}")
    for _ in range(600):
        t.r.step_frame()
        if not t.r.r("PanT"):
            break
    while t.r.r("FrameCtr") & 63 != 3:               # (just past the clock's frame)
        t.r.step_frame()
    t.poke("ClockW", 18)
    run0 = t.sc("RunLoW") + 256 * t.sc("RunHiW")
    for _ in range(128):
        t.r.step_frame()
    c.that("the clocks count a second every 64 frames while the stick is live: the stage's down, the run's up",
           t.sc("ClockW") == 16 and t.sc("RunLoW") + 256 * t.sc("RunHiW") == run0 + 2,
           f"clock {t.sc('ClockW')}, run {t.sc('RunLoW') + 256 * t.sc('RunHiW') - run0}")
    c.that("with sixteen seconds left the sky is still the room's", t.sc("EmberW") == 0, f"Ember {t.sc('EmberW'):02X}")
    for _ in range(64):
        t.r.step_frame()
    skies = [frozenset(t.sky()) for _ in range(40)]
    c.that("under sixteen it pulses ember, 16 frames on and 16 off",
           t.sc("ClockW") == 15 and frozenset({ember}) in skies and any(ember not in k for k in skies),
           f"clock {t.sc('ClockW')}, {len(set(skies))} skies")
    t.poke("ClockW", 0)
    for _ in range(70):
        if t.in_score():
            break
        t.r.step_frame()
    c.that("when the clock runs out, the score", t.in_score(), f"pc ${t.r.m.pc:04X}")
    t.poke("RunLoW", 312 & 255)                      # a run's numbers: 31 stages, 312 seconds
    t.poke("RunHiW", 312 >> 8)
    t.r.step_frame()
    ys, xs, back = digits(t.r)
    c.that("the score is quiet", t.r.m.aud[4] == 0 and t.r.m.aud[5] == 0, f"{t.r.m.aud}")
    c.that("the stages finished and the run's time, in white on ember: two digits, a gap, three",
           len(ys) == 14 and back == {ember} and xs and xs[0] < 60 and xs[-1] > 90
           and not any(67 <= x < 75 for x in xs), f"rows {ys[:1]}..{ys[-1:]}, x {xs[:1]}..{xs[-1:]}, back {sorted(back)}")
    t.r.step_frame(fire=True)
    t.r.step_frame()
    c.that("fire in the score's first beat does nothing", t.in_score())
    for _ in range(70):
        t.r.step_frame()
    t.r.step_frame(fire=True)
    for _ in range(3):
        t.r.step_frame()
    c.that("then fire: the title, still the endless game",
           not t.in_score() and t.sc("TitleW") == 1 and t.sc("ModeW") == 0x80 and t.sc("FlipW") == 0,
           f"Title {t.sc('TitleW')}, Mode {t.sc('ModeW'):02X}")
    c.that("every frame of it 262 lines: the score's, and the frame it gives way to the title in",
           set(t.r.lines) == {262}, f"{sorted(set(t.r.lines))}")

    print("the narration")
    n = Teller(rom, sym)
    n.run(4)
    pages = n.r.table("PageRows", sym["NUM_PAGES"], 5)    # (the story banks' tables)
    last = n.r.table("PageLast", sym["NUM_PAGES"], 5)
    n.r.step_frame(fire=True)
    n.r.step_frame()
    c.that("story: fire on the title begins the narration", n.sc("StoryW") == sym["STORY_OPEN"],
           f"Story {n.sc('StoryW')}, open {sym['STORY_OPEN']}")
    del n.r.lines[:]
    shots, loud = [], 0
    for _ in range(sym["REVEAL_T"] * 2 + 2):
        shots.append(text_rows(P.render(P.frame(n.r))))
        loud |= n.r.m.aud[4] | n.r.m.aud[5]
    lows = [lit[-1] if lit else None for lit, _ in shots]
    highs = {lit[0] for lit, _ in shots if lit}
    step = [lows[0], lows[sym["REVEAL_T"] + 1], lows[2 * sym["REVEAL_T"] + 1]]
    c.that("small white text on black, its first row at once, a row more every REVEAL_T frames",
           all(cols <= {0, COL_TEXT} for _, cols in shots) and len(highs) == 1
           and None not in step and step[0] < step[1] < step[2] and step[1] - step[0] == step[2] - step[1] == 12,
           f"lowest lit rows {step}, tops {sorted(highs)}")
    page, turned, shown_all = n.sc("StoryW"), 0, True
    for _ in range(12):                              # every page of the opening's
        n.r.step_frame(fire=True)                    # fire: the rest of the page,
        n.r.step_frame()
        shown_all &= n.sc("ShownW") == pages[page - 1]
        n.r.step_frame(fire=True)                    # fire again: the next
        n.r.step_frame()
        turned += 1
        if last[page - 1]:
            break
        page += 1
        shown_all &= n.sc("StoryW") == page
    n_open = next(i for i in range(sym["STORY_OPEN"], sym["NUM_PAGES"] + 1) if last[i - 1]) - sym["STORY_OPEN"] + 1
    c.that("fire shows the rest of a page, and fire again turns it, through the screen's pages",
           shown_all and turned == n_open, f"{turned} pages of {n_open}")
    c.that("after the screen's last page the game goes on: the opening's hold, then the room grows",
           n.sc("StoryW") == 0 and n.sc("TitleW") == 0 and n.sc("OpenW") == 1, f"Story {n.sc('StoryW')}, "
           f"Title {n.sc('TitleW')}, Open {n.sc('OpenW')}")
    c.that("every frame of it 262 lines", set(n.r.lines) == {262}, f"{sorted(set(n.r.lines))}")
    c.that("and quiet, as the title is", not loud, f"volume {loud}")
    m = Teller(rom, sym)
    m.run(4)
    for _ in range(2):
        m.r.step_frame(select=True)
        m.r.step_frame()
    m.r.step_frame(fire=True)
    m.r.step_frame()
    m.r.step_frame()
    c.that("the endless game has none", m.sc("ModeW") & 0x80 and m.sc("StoryW") == 0 and not m.told,
           f"Mode {m.sc('ModeW'):02X}, Story {m.sc('StoryW')}")

    print("the choices (decision #90)")
    CH = {k: sym[f"CH_{k}"] for k in ("READ", "NOMUSIC", "QUIET", "NOWORDS")}
    MENU = sym["MENU_PAGE"]

    def push(t, stick="", n=3, **kw):
        t.r.step_frame(stick=stick, **kw)
        for _ in range(n):
            t.r.step_frame()

    k = Teller(rom, sym)
    k.run(4)
    del k.r.lines[:]
    push(k, "D")
    rows = [k.sc("MenuRowsW", 8 - i) for i in range(9)]
    want = list(range(sym["MENU_THOUGHT"])) + [sym["MROW_BLANK"], sym["MROW_GAME"], sym["MROW_SOUND"],
                                               sym["MROW_WORDS"]]
    lit, cols = text_rows(P.render(P.frame(k.r)))
    c.that("the stick on the title opens the choices: THE MENU HAS GROWN. SO HAS EVERYONE ELSE., "
           "then the game, the sound, the words, white on black",
           k.sc("StoryW") == MENU and k.sc("MenuCurW") == 2 and rows == want and cols <= {0, COL_TEXT}
           and len(lit) == 8 * 10, f"Story {k.sc('StoryW')}, rows {rows}, {len(lit)} lit lines")
    games = []
    for _ in range(5):
        push(k, "R")
        games.append((k.sc("ModeW"), k.sc("ChoicesW") & CH["READ"], k.sc("EmberW")))
    c.that("right steps the game, Game 2's four and more: two players, endless (an ember sky), endless with two, "
           "just reading, one player",
           games == [(0x40, 0, 0), (0x80, 0, 0xFF), (0xC0, 0, 0xFF), (0, CH["READ"], 0), (0, 0, 0)], f"{games}")
    push(k, "L")
    c.that("and left steps back: from one player round to just reading",
           (k.sc("ModeW"), k.sc("ChoicesW") & CH["READ"]) == (0, CH["READ"]), f"Mode {k.sc('ModeW'):02X}")
    push(k, "R")
    push(k, "D")
    sounds = []
    for _ in range(3):
        push(k, "R")
        sounds.append(k.sc("ChoicesW") & (CH["NOMUSIC"] | CH["QUIET"]))
    push(k, "D")
    push(k, "R")
    c.that("down to the sound: no music, off, on again; down to the words: off",
           sounds == [CH["NOMUSIC"], CH["QUIET"], 0] and k.sc("ChoicesW") == CH["NOWORDS"]
           and k.sc("MenuCurW") == 0, f"{sounds}, choices {k.sc('ChoicesW'):02X}")
    push(k, reset=True)
    push(k)
    c.that("RESET keeps the choices", k.sc("ChoicesW") == CH["NOWORDS"] and k.sc("TitleW") == 1
           and k.sc("StoryW") == 0, f"choices {k.sc('ChoicesW'):02X}")
    push(k, "D")
    push(k, "U")
    c.that("up from the top row: the title again", k.sc("StoryW") == 0 and k.sc("TitleW") == 1)
    push(k, fire=True)
    c.that("the words off: fire begins the story with no page, the opening goes on",
           k.sc("StoryW") == 0 and k.sc("TitleW") == 0 and not [p_ for p_ in k.told if p_ != MENU],
           f"told {sorted(set(k.told))}")
    c.that("the choices: every frame 262 lines", set(k.r.lines) <= {262}, f"{sorted(set(k.r.lines))}")

    def heard(choices, frames=500):
        """Volumes in play with these choices: (channel 0's, channel 1's)."""
        h = Teller(rom, sym)
        h.run(4)
        h.poke("ChoicesW", choices | CH["NOWORDS"])
        h.r.step_frame(fire=True)
        v0, v1 = set(), set()
        for i in range(frames):
            h.r.step_frame(fire=i % 30 < 2)
            v0.add(h.r.m.aud[4])
            v1.add(h.r.m.aud[5])
        return v0, v1
    v0, v1 = heard(CH["NOMUSIC"])
    c.that("no music: channel 1 silent, the effects still sound on channel 0", v1 == {0} and v0 - {0},
           f"{sorted(v0)} {sorted(v1)}")
    v0, v1 = heard(CH["QUIET"])
    c.that("the sound off: silence", v0 == v1 == {0}, f"{sorted(v0)} {sorted(v1)}")

    j = Teller(rom, sym)
    j.run(4)
    j.poke("ChoicesW", CH["READ"])
    del j.r.lines[:]
    j.r.step_frame(fire=True)
    j.r.step_frame()
    lows, loud = [], 0
    for _ in range(40):
        lit, _ = text_rows(P.render(P.frame(j.r)))
        lows.append(lit[0] if lit else None)
        loud |= j.r.m.aud[4] | j.r.m.aud[5]
    c.that("just reading: the first page rises up the screen, a double line a frame",
           j.sc("StoryW") == 1 and None not in lows and all(a_ - b_ == 2 for a_, b_ in zip(lows, lows[1:])),
           f"tops {lows[:4]}...")
    order, gone = [1], 0
    for _ in range(20000):
        j.r.step_frame()
        p_ = j.sc("StoryW")
        if p_ != order[-1]:
            order.append(p_)
        if p_ == 0:
            break
    c.that("every page in turn, through the three story banks, then the title (no room played)",
           order == list(range(1, sym["NUM_PAGES"] + 1)) + [0] and j.sc("TitleW") == 1,
           f"{order[:5]}...{order[-3:]}")
    c.that("just reading: every frame 262 lines, and quiet", set(j.r.lines) == {262} and not loud,
           f"{sorted(set(j.r.lines))}")
    j.r.step_frame(fire=True)
    j.r.step_frame()
    j.r.step_frame(fire=True)
    j.r.step_frame()
    c.that("fire while reading: the next page now", j.sc("StoryW") == 2, f"Story {j.sc('StoryW')}")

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
    ticks, took, heard = {"due": 0, "wrong": []}, {}, []    # heard: each frame's room, glow,
                                                             # audio registers and effect
    plain = g.r.step_frame

    def counted(**kw):                               # the run's clock, frame by frame:
        live = not (g.sc("OpenW") or g.sc("DoneW") or g.r.r("PanT") or g.in_score())
        run0 = g.sc("RunLoW") + 256 * g.sc("RunHiW")  # a second on its frame of every 64,
        out = plain(**kw)                            # if the stick was live then
        heard.append((g.room(), g.sc("DoneW"), tuple(g.r.m.aud), g.sc("SoundIdW"), g.sc("SoundTW")))
        due = int(live and g.r.r("FrameCtr") & 63 == 1)
        ticks["due"] += due
        if g.sc("RunLoW") + 256 * g.sc("RunHiW") - run0 != due:
            ticks["wrong"].append((g.r.frame, g.room()))
        return out
    g.r.step_frame = counted
    g.start()
    start = g.r.frame
    home = g.play_route(routes.get("0", []))
    took[0] = g.r.frame - start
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
    if g.telling:                                    # (its narration's frame: then the room)
        rows, srcs = g.picture()
    y = g.band_row(14)                               # (the view opens on its homes)
    pf = {x for x in range(160) if srcs[y][x] == "PF"}
    c.that("and room 2 drawn: the top step, under Alex's home, 64 to 96", pf == set(range(64, 96)), f"{sorted(pf)[:3]}")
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
        # who has to be home: the cast, but in the last stage Flicker has
        # no home and stays holding the door (decision #82)
        need = g.table("DoneMask", sym["NUM_ROOMS"])[g.room()]
        mask, want = g.r.r("HomeMask"), sum(1 << ci for ci in cast) & need
        c.that(f"the solver's route ends with all {bin(want).count('1')} standing home",
               g.done() and mask == want and g.here() & want == want,
               f"room {g.room() + 1}, HomeMask {mask:04b}, Here {g.here():04b}: run `make routes`")
        if gated and want != sum(1 << ci for ci in cast):
            sw_f, sw_band = g.table("SwFlick", sym["NUM_ROOMS"]), g.table("SwBand", sym["NUM_ROOMS"])
            far = g.gate_to(room)
            c.that("Flicker can't follow: it held the door, its switch is the only one, and only it can hold it",
                   not g.is_here(3) and g.sc("OnSwW") == 1 << 3 and sw_f[room] and sw_band[far] == 255
                   and not (want >> 3 & 1),
                   f"Flicker here {g.is_here(3)}, OnSw {g.sc('OnSwW'):04b}, its switch Flicker's {sw_f[room]}, "
                   f"far room's switch band {sw_band[far]}")
        if gated:
            through = [h for rm, h in seen if rm != room]
            # (a take can pass through the first room and back with
            # nobody new across: allowed, as long as nobody goes back)
            c.that("they all came through the gate, and nobody went back",
                   g.room() == g.gate_to(room) and len(seen) >= 2 * bin(want).count("1") - 1 and through and through[-1] == want
                   and all(x_ & ~y_ == 0 for x_, y_ in zip(through, through[1:])),
                   f"{[(rm, format(h, '04b')) for rm, h in seen]}")
        if static and not sym["BACK_ROOMS"] >> room & 1:   # Flicker's stack goes through it,
            c.that("and nobody touched the static on the way", g.r.r("BackN") == back0,   # or it is
                   f"sent back {g.r.r('BackN') - back0} times")                         # a wall
        elif static:                                 # without Flicker, it is the way back
            c.that("and someone went back to their lamp by the static, on purpose", g.r.r("BackN") > back0,
                   f"sent back {g.r.r('BackN') - back0} times")
        c.that("in frames of 262 lines, the frames of a gate too", not g.timing, f"{g.timing[:3]}")
        took[room] = g.r.frame - start
        print(f"  ({len(routes.get(str(room), []))} moves, {(g.r.frame - start) / 60:.0f} seconds of play)")
        if not g.done():                             # (unfinished, it would never leave the room)
            print(f"\n{c.n - len(c.fails)} of {c.n} checks pass")
            sys.exit(1)
        g.next_room()
    c.that("after the last room's glow the world turns over: room 1 again, the three on the totem, Flicker gone",
           [(g.x(i), g.feet(i)) for i in range(3)] == [(76, 184), (72, 216), (76, 200)]
           and g.cast() == [0, 1, 2] and g.x(FLICKER) == 200 and g.sc("FlipW") == 0x1F,
           f"room {g.room() + 1}, {[(g.x(i), g.feet(i)) for i in range(4)]}, Flip {g.sc('FlipW'):02X}")

    print("the rooms again, the world turned over")
    stage_rooms = g.r.table("StageRooms", sym["NUM_STAGES"])
    finished = 0
    for first in stage_rooms:
        if g.room() != first:
            break
        for mv in routes.get(str(first), []):
            if g.done():
                break
            g.play(mv)
        g.settle()
        if not g.done():
            break
        finished += 1
        if first != stage_rooms[-1]:
            g.next_room()
    c.that("every route finishes its room the second time too", finished == len(stage_rooms) and not g.timing,
           f"{finished} of {len(stage_rooms)}, at room {g.room() + 1}; {g.timing[:3]}")
    at = g.r.table("StoryAt", sym["NUM_ROOMS"])
    want = [sym["STORY_OPEN"]] + [p_ for p_ in at if p_] + [sym["STORY_CLOSE"]]
    pages = g.r.table("PageLast", sym["NUM_PAGES"], 5)
    firsts = [p_ for p_ in g.told if p_ == 1 or pages[p_ - 2]]   # each screen's first page
    c.that("the narration: the opening's, each room's that has one, the closing's, and none the second time",
           firsts == want, f"{firsts} against {want}")

    print("the sound")
    AC0, AC1, AF0, AF1, AV0, AV1 = range(6)          # the audio registers, as vcs.py keeps them
    journey = g.r.table("Journey", 64, 7)
    jbass = g.r.table("JourneyBass", 16, 7)
    jbase = g.r.table("JumpBase", 4, 7)
    note = g.r.table("HomeNote", 4, 7)
    lament = [28, 28, 128, 23, 23, 128, 18, 18, 15, 15, 128, 17, 17, 128, 18, 18]
    c.that("the journey begins with Game 1's lament, note for note", journey[:16] == lament, f"{journey[:16]}")
    play = [h for h in heard if not h[1]]
    strikes, prev = [], 0
    for rm, _, a_, _, _ in play:                     # room 1: who strikes what
        if rm != 0:
            break
        if a_[AV1] == 5 and prev != 5:
            strikes.append(a_[AF1])
        prev = a_[AV1]
    tune = [v for v in journey if v < 128]
    at = next((i for i in range(len(tune)) if strikes[:8] == (tune * 2)[i:i + 8]), None)
    c.that("channel 1 plays the journey on a pure tone, struck loud then held soft",
           at == 0 and len(strikes) > 20 and strikes == tune[:len(strikes)]
           and all(a_[AC1] == 4 for _, _, a_, _, _ in play if a_[AV1]),
           f"{strikes[:12]}... from note {at}")
    bass = [a_ for _, _, a_, sid, st in play if a_[AV0] == 3 and a_[AC0] == 12]
    c.that("channel 0 holds the bass under it between effects", bass and all(a_[AF0] in jbass for a_ in bass),
           f"{len(bass)} frames")
    jumps = [(sid - 8, st, a_) for _, _, a_, sid, st in play if 8 <= sid < 12 and a_[AC0] == 4 and st]
    who = {c_ for c_, _, _ in jumps}
    c.that("a jump is a rising tone pitched by who jumped, and Flicker's flickers",
           who == {0, 1, 2, 3} and all(a_[AF0] == jbase[c_] + st for c_, st, a_ in jumps)
           and {a_[AV0] for c_, st, a_ in jumps if c_ == 3} == {0, 6},
           f"jumped: {sorted(who)}; first wrong: "
           f"{next(((c_, st, a_) for c_, st, a_ in jumps if a_[AF0] != jbase[c_] + st), None)}, "
           f"Flicker's volumes {sorted({a_[AV0] for c_, st, a_ in jumps if c_ == 3})}")
    arrive = {sid - 16: a_[AF0] for _, _, a_, sid, st in play if sid >= 16 and a_[AV0] == 6}
    c.that("a home reached is its owner's note: Stella G, Alex Bb, Marcus Eb, Flicker C (the last home plays "
           "the homecoming instead)", {0, 1, 2} <= set(arrive) and all(arrive[i] == note[i] for i in arrive),
           f"{arrive}")
    c.that("the static sending someone back is noise", any(a_[AC0] == 8 and a_[AV0] for _, _, a_, _, _ in play))
    gate = {a_[AF0] for _, _, a_, sid, st in play if sid == 6 and st and a_[AC0] == 4}
    c.that("a switch stood on, the gate opening: G, then high Eb", gate == {18, 11}, f"{sorted(gate)}")

    def coming(room):
        """The notes channel 0 played as the room glowed, and the rests
        between them (12 frames a slot)."""
        out, last, run = [], None, 0
        for rm, done, a_, _, _ in heard:
            if rm != room or not done:
                continue
            v = a_[AF0] if a_[AV0] == 6 and a_[AC0] == 4 else ("chord" if a_[AV1] and a_[AC1] == 12 else None)
            if v != last:
                if last is not None or run >= 10:
                    out.append((last if last is not None else "rest", run))
                last, run = v, 0
            run += 1
        return [v for v, n in out if v == "rest" or n >= 10]
    four = coming(4)                                 # room 5, the first with four home
    c.that("the homecoming: each home's note in turn, Marcus to Flicker, then the chord",
           four[:5] == [note[2], note[0], note[1], note[3], "chord"], f"room 5: {four}")
    last = max(rm for rm, *_ in heard if rm < 14 and g.gate_to(rm) != 255)
    cost = coming(last)
    c.that("the last stage's: Flicker held the door, so a rest where its note was",
           cost[:5] == [note[2], note[0], note[1], "rest", "chord"], f"room {last + 1}: {cost}")
    for _ in range(sym["DONE_T"] + 40):
        if g.in_score():
            break
        g.r.step_frame()
    run = g.sc("RunLoW") + 256 * g.sc("RunHiW")
    c.that("after the last room the second time, the score", g.in_score(), f"pc ${g.r.m.pc:04X}")
    g.r.step_frame()
    ys, xs, back = digits(g.r)
    c.that("the run's time alone, in white on black: three digits in the middle",
           len(ys) == 14 and back <= {0, 0x1C} | set(range(0xA0, 0xB0)) and xs and 67 <= xs[0] and xs[-1] < 91,
           f"rows {ys[:1]}..{ys[-1:]}, x {xs[:1]}..{xs[-1:]}, back {sorted(back)}")
    gold, sliver = specks(g.r)
    for _ in range(3):
        g.r.step_frame()
    gold2, _ = specks(g.r)
    fell = {(x, y + 1) for x, y in gold} & gold2
    c.that("the closing screen: the static, falling, a line every 4 frames, above the number and below it",
           len(gold) > 100 and len(fell) > 0.8 * len(gold)
           and any(y < ys[0] for _, y in gold) and any(y > ys[-1] for _, y in gold)
           and not any(ys[0] <= y <= ys[-1] for _, y in gold),
           f"{len(gold)} gold pixels, {len(fell)} of them a line lower 4 frames on")
    sy = sorted({y for _, y in sliver})
    sx = sorted({x for x, _ in sliver})
    c.that("and under the number a sliver of colour: hue A, nobody's (#27), 16 lines down, 8 tall, as wide as the digits",
           sy == list(range(ys[-1] + 18, ys[-1] + 26)) and sx and abs(sx[0] - xs[0]) <= 2 and abs(sx[-1] - xs[-1]) <= 2
           and not {(x, y) for x, y in gold if sy and sy[0] <= y <= sy[-1]},
           f"rows {sy[:1]}..{sy[-1:]} (digits end {ys[-1]}), x {sx[:1]}..{sx[-1:]} (digits {xs[0]}..{xs[-1]})")
    c.that("every frame of it 262 lines", set(g.r.lines[-8:]) == {262}, f"{g.r.lines[-8:]}")
    c.that("its clock counted a second every 64 frames the stick was live, and at no other time, both ways up",
           not ticks["wrong"] and run == ticks["due"] and run > 60,
           f"{run} s, {ticks['due']} due, wrong at {ticks['wrong'][:3]}")
    for _ in range(70):
        g.r.step_frame()
    g.r.step_frame(fire=True)
    for _ in range(3):
        g.r.step_frame()
    c.that("fire, after a beat: the title, the story, the right way up",
           g.sc("TitleW") == 1 and g.sc("ModeW") == 0 and g.sc("FlipW") == 0 and g.room() == 0,
           f"Title {g.sc('TitleW')}, Mode {g.sc('ModeW'):02X}, Flip {g.sc('FlipW'):02X}")
    c.that("every stage's least clock leaves the solver's route a quarter to spare",
           all(took[rm] / 64 <= 0.75 * t.r.table("StageClock", sym["NUM_STAGES"])[i] for i, rm in enumerate(stage_rooms)),
           f"{[(rm + 1, round(took[rm] / 64, 1)) for rm in stage_rooms]} against "
           f"{t.r.table('StageClock', sym['NUM_STAGES'])}")

    print("the world turned over")
    # Two consoles, the same stick, one with the world turned over. The
    # rules must not know: the same memory, frame for frame. And the
    # picture must be the other's, top for bottom: the playfield du for
    # du, and every character a du higher (see PrepSprites).
    up, over = Game(rom, sym), Game(rom, sym)
    up.start()
    over.start()
    over.turn()
    rng = random.Random(a.seed)
    stick, hold, differ, wrong, lengths, late, n = "", 0, None, [], set(), 0, 0
    for f in range(1200):
        if hold == 0:
            stick, hold = rng.choice(["", "L", "R", "L", "R", "D"]), rng.randrange(4, 30)
        hold -= 1
        fire = rng.random() < 0.08
        if f % 9:
            up.r.step_frame(stick=stick, fire=fire)
            over.r.step_frame(stick=stick, fire=fire)
        else:
            n += 1
            su, so = [], []
            ru = P.render(P.frame(up.r, stick=stick, fire=fire), su)
            ro = P.render(P.frame(over.r, stick=stick, fire=fire), so)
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

    print("two players (decision #93)")
    NOBODY = 0xFF

    def held(g):
        return g.r.r("Active"), g.sc("Active2W")

    def press(g, **kw):
        """A button pressed for two frames, then let go for two: the
        players take turns a frame each, so a press, and a release, must
        last both."""
        g.step(**kw)
        g.step(**kw)
        g.step()
        g.step()

    def two_up():
        """The story with two players, at the first frame the stick is live."""
        g = Title(rom, sym)
        g.run(4)
        g.r.step_frame(select=True)
        g.r.step_frame()
        g.start()
        return g

    g = two_up()
    c.that("the first player holds Stella and the second Alex, as in Game 2", held(g) == (STELLA, ALEX),
           f"held {held(g)}")
    x0 = [g.x(i) for i in range(4)]
    for _ in range(20):
        g.step(stick="L", stick2="R")
    c.that("both sticks at once: Stella walks left, Alex right, Marcus stays",
           g.x(STELLA) < x0[STELLA] and g.x(ALEX) > x0[ALEX] and g.x(MARCUS) == x0[MARCUS],
           f"x {x0[:3]} -> {[g.x(i) for i in range(3)]}")
    for _ in range(90):                              # (Alex walked off the totem: down first)
        g.step()
    g.step(fire2=True)
    g.step(fire2=True)
    rose = False
    for _ in range(8):
        rose = rose or g.r.r("CharVYHi", ALEX) >= 0x80
        g.step()
    c.that("the second's button jumps Alex, and nobody else",
           rose and g.r.r("OnGround", STELLA) and g.r.r("OnGround", MARCUS), f"Alex rose {rose}")
    for _ in range(90):
        g.step()
    took = []
    for who in (2, 2, 2):                            # down and fire, three times, the second's
        press(g, stick2="D", fire2=True)
        took.append(g.sc("Active2W"))
    c.that("the second's down and fire takes the next nobody holds: Marcus, Alex, Marcus (never Stella)",
           took == [MARCUS, ALEX, MARCUS] and g.r.r("Active") == STELLA, f"{took}")
    here = g.sc("HereW")
    g.poke("HereW", here & ~(1 << ALEX))             # Alex out of the room: nobody free in view
    press(g, stick2="D", fire2=True)
    let_go = g.sc("Active2W")
    xm = g.x(MARCUS)
    for _ in range(10):
        g.step(stick2="R")
    still = g.x(MARCUS) == xm
    g.poke("HereW", here)
    press(g, stick2="D", fire2=True)
    c.that("with nobody else free in view, down and fire lets go: the stick moves nobody, and down and fire "
           "takes one again", let_go == NOBODY and still and g.sc("Active2W") not in (NOBODY, g.r.r("Active")),
           f"held {let_go:02X}, then {g.sc('Active2W')}")
    firsts = []
    for _ in range(4):
        press(g, stick="D", fire=True)
        firsts.append(g.r.r("Active"))
    c.that("the first's down and fire passes over the second's too",
           g.sc("Active2W") not in firsts and len(set(firsts)) > 1, f"{firsts}, the second's {g.sc('Active2W')}")
    c.that("two players: frames of 262 lines, everyone drawn right", not g.timing and not g.bad,
           f"{g.timing[:3]} {g.bad[:2]}")

    # A gate, gone through by the second player alone: the solver's route
    # for the first gated room, on the rules alone, to the move that
    # takes someone through; then that move again, the second's, with
    # the first holding someone who stays behind
    g = Game(rom, sym)
    g.start()
    g.fast = True
    while g.gate_to(g.room()) == 255:
        g.play_route(routes.get(str(g.room()), []))
        g.next_room()
    room = g.room()
    for mv in routes.get(str(room), []):
        snap = g.snap()
        g.play(mv)
        if g.room() != room and not mv.startswith("take"):
            break
        room = g.room()                              # (a hand-over to the other room)
    g.restore(snap)
    goer = g.r.r("Active")
    stayer = next(ci for ci in g.cast() if ci != goer and g.is_here(ci) and not g.r.r("Fused") >> ci & 1)
    g.slow()
    g.step()                                         # (a whole frame first: slow() starts mid-frame)
    g.timing.clear()
    g.poke("ModeW", g.sc("ModeW") | 0x40)
    g.r.w("Active", stayer)
    g.poke("Active2W", goer)
    what, _, arg = mv.partition(" ")
    for _ in range(60):
        g.step(stick2=arg[:1], fire2=what == "jump")
        if g.room() != room:
            break
    g.step()
    c.that("the second goes through a gate: still holding who went, and the first, whose character stayed "
           "behind, lets go (decision #93)",
           g.room() != room and g.sc("Active2W") == goer and g.r.r("Active") == NOBODY,
           f"room {room + 1} -> {g.room() + 1}, held {held(g)}")
    free = [ci for ci in g.cast() if g.is_here(ci) and ci != goer]
    press(g, stick="D", fire=True)
    c.that("and down and fire takes someone in the new room, if anyone is free there",
           g.r.r("Active") in free if free else g.r.r("Active") == NOBODY, f"held {held(g)}, free {free}")
    c.that("through the gate, frames of 262 lines", not g.timing, f"{g.timing[:3]}")

    print(f"two players, random play: {a.frames:,} frames in the static room with all four, each way up")
    for over in (False, True):
        g = Game(rom, sym)
        g.start()
        g.fast = True
        while not (len(g.cast()) == 4 and g.sc("PlainW") == 0xFF):
            g.play_route(routes.get(str(g.room()), []))
            g.next_room()
        g.slow()
        if over:
            g.turn()
        g.poke("ModeW", g.sc("ModeW") | 0x40)
        g.poke("Active2W", ALEX)
        g.run(2)
        g.timing.clear()
        m = g.r.m.margins
        for t_ in ("VS_TIM", "VB_TIM", "OS_TIM"):
            m[sym[t_]] = []
        rng = random.Random(a.seed + 1)
        sticks, holds = ["", ""], [0, 0]
        for f in range(a.frames):
            if g.done():
                break
            for k in (0, 1):
                if holds[k] == 0:
                    sticks[k], holds[k] = rng.choice(["", "L", "R", "L", "R", "D"]), rng.randrange(4, 40)
                holds[k] -= 1
            g.step(look=(f % 10 == 0 and not over), stick=sticks[0], fire=rng.random() < 0.08,
                   stick2=sticks[1], fire2=rng.random() < 0.08)    # (turned over by a poke mid-room,
                                                                    # Flicker draws wrong, one player or two:
                                                                    # the test's, so the picture is looked at
                                                                    # the right way up only, as above)
        way = "the world turned over" if over else "the right way up"
        c.that(f"every frame 262 lines, everyone drawn right, {way}", not g.timing and not g.bad,
               f"{len(g.timing)} bad frames, first {g.timing[:3]}, {g.bad[:2]}")
        print(f"  (overscan: at worst {min(m[sym['OS_TIM']], default='-')} ticks spare; vertical blank: "
              f"{min(m[sym['VB_TIM']], default='-')})")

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
        while not (len(g.cast()) == 4 and g.sc("PlainW") == 0xFF):   # to Flicker's room, on the
            g.play_route(routes.get(str(g.room()), []))              # rules alone
            g.next_room()
        g.slow()
        if over:
            g.turn()
        g.run(2)
        g.timing.clear()
        home = g.play_route(routes.get(str(g.room()), []))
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
    print("the story's clock (decision #95)")
    CLOCK, LOW = sym["STORY_CLOCK"], sym["CLOCK_LOW"]

    def clocked(left_a, menu=False):
        """The story begun with the left difficulty switch set, from the
        title or the choices, to the first frame the stick is live."""
        k = Title(rom, sym)
        k.r.left_a = left_a
        k.run(4)
        if menu:
            k.r.step_frame(stick="D")
            k.run(3)
        k.start()
        return k

    k = clocked(False)
    for _ in range(64 * 3):
        k.step()
    c.that("with the switch at B the story has no clock", k.sc("ClockW") == 0xFF and k.r.r("PanT") == 0,
           f"clock {k.sc('ClockW')}")
    for menu in (False, True):
        k = clocked(True, menu)
        c.that(f"at A, a minute on the first stage, begun from the {'choices' if menu else 'title'}",
               k.room() == 0 and k.sc("ClockW") == CLOCK and k.sc("StageW") == 0 and k.sc("EmberW") == 0,
               f"room {k.room() + 1}, clock {k.sc('ClockW')}, stage {k.sc('StageW')}")
    start = [(k.x(i), k.feet(i)) for i in k.cast()]
    for _ in range(64 * 4 + 2):
        k.step(stick="R")
    c.that("it counts a second every 64 frames the stick is live",
           CLOCK - 5 <= k.sc("ClockW") <= CLOCK - 4, f"clock {k.sc('ClockW')} after 258 frames")
    moved = [(k.x(i), k.feet(i)) for i in k.cast()] != start
    k.poke("ClockW", LOW + 1)
    for _ in range(64 * 2):
        k.step()
    skies = set()
    for _ in range(40):
        skies |= k.sky()
    c.that("in its last sixteen seconds the sky pulses ember",
           k.sc("EmberW") == 0x10 and ember in skies and len(skies) > 1, f"Ember {k.sc('EmberW'):02X}, sky {skies}")
    run0, told0 = k.sc("RunLoW") + 256 * k.sc("RunHiW"), len(k.told)
    k.poke("ClockW", 1)
    for _ in range(64 * 2 + 4):
        k.step()
        if k.r.r("PanT"):
            break
    for _ in range(600):
        if not k.r.r("PanT"):
            break
        k.step()
    c.that("at zero the stage starts over: room 1, everyone where they began, a minute again, no ember, no words",
           moved and k.room() == 0 and [(k.x(i), k.feet(i)) for i in k.cast()] == start
           and k.sc("ClockW") in (CLOCK, CLOCK - 1) and k.sc("EmberW") == 0 and len(k.told) == told0
           and k.sc("FlipW") == 0,
           f"room {k.room() + 1}, {[(k.x(i), k.feet(i)) for i in k.cast()]} against {start}, "
           f"clock {k.sc('ClockW')}, Ember {k.sc('EmberW'):02X}, pages {k.told[told0:]}")
    c.that("and the journey's time kept counting", k.sc("RunLoW") + 256 * k.sc("RunHiW") > run0,
           f"{run0} then {k.sc('RunLoW') + 256 * k.sc('RunHiW')}")

    # a gated pair: run out in its second room, and the stage starts in its first
    bad = list(k.timing)
    k.fast = True                                # (to the pair on the rules alone)
    pair = next(rm for rm in stage_rooms if k.gate_to(rm) != 255)
    while k.room() != pair:
        k.play_route(routes.get(str(k.room()), []))
        k.next_room()
    k.slow()
    k.run(2)
    k.timing.clear()                             # (the frame back from the rules alone)
    for mv in routes.get(str(pair), []):
        if k.room() != pair:
            break
        k.play(mv)
    beyond = k.room()
    k.poke("ClockW", 1)
    for _ in range(64 * 2 + 4):
        k.step()
        if k.room() != beyond:
            break
    c.that("run out in a pair's second room, and it starts over in the first, everyone in it",
           beyond == k.gate_to(pair) and k.room() == pair and k.here() & sum(1 << i for i in k.cast()) == sum(
               1 << i for i in k.cast()) and k.sc("StageW") == pair and k.sc("ClockW") == CLOCK,
           f"room {beyond + 1} to {k.room() + 1}, Here {k.here():04b}, stage {k.sc('StageW')}, clock {k.sc('ClockW')}")
    for _ in range(600):
        if not k.r.r("PanT"):
            break
        k.step()
    k.poke("ClockW", LOW - 1)                    # its last seconds, then plenty
    for _ in range(64 + 2):
        k.step()
    low = k.sc("EmberW")
    k.poke("ClockW", 100)
    k.r.left_a = False                           # and the switch to B, mid-stage
    home = k.play_route(routes.get(str(pair), []))
    k.next_room()
    c.that("the switch is read as a stage begins: to B, and the next has no clock, nor ember",
           low == 0x10 and home and k.sc("ClockW") == 0xFF and k.sc("EmberW") == 0,
           f"ember low {low:02X}, finished {home}, clock {k.sc('ClockW')}, Ember {k.sc('EmberW'):02X}")
    c.that("in frames of 262 lines", not bad and not k.timing, f"{bad[:3]} {k.timing[:3]}")

    print("SELECT starts the stage again, in the story (decision #97)")

    def restarts(k, frames, **kw):
        """Frames with a button held; how many times the stage began again
        (the view's hold on the homes starting over)."""
        n = 0
        for _ in range(frames):
            was = k.r.r("PanT")
            k.step(**kw)
            n += k.r.r("PanT") > was
        return n

    k = clocked(False)
    start = [(k.x(i), k.feet(i)) for i in k.cast()]
    for _ in range(90):
        k.step(stick="R")
    run0, told0 = k.sc("RunLoW") + 256 * k.sc("RunHiW"), len(k.told)
    moved = [(k.x(i), k.feet(i)) for i in k.cast()] != start
    n = restarts(k, 200, select=True)            # held: once a press
    for _ in range(600):
        if not k.r.r("PanT"):
            break
        k.step()
    c.that("SELECT, held: room 1 begins again once, everyone where they began, no words, no clock",
           moved and n == 1 and k.room() == 0 and [(k.x(i), k.feet(i)) for i in k.cast()] == start
           and len(k.told) == told0 and k.sc("ClockW") == 0xFF,
           f"{n} restarts, room {k.room() + 1}, {[(k.x(i), k.feet(i)) for i in k.cast()]} against {start}, "
           f"pages {k.told[told0:]}, clock {k.sc('ClockW')}")
    c.that("and the journey's time kept counting", k.sc("RunLoW") + 256 * k.sc("RunHiW") > run0, f"{run0}")
    k.step()
    n = restarts(k, 4, select=True)
    c.that("let go and pressed again: again", n == 1, f"{n} restarts")
    for _ in range(600):
        if not k.r.r("PanT"):
            break
        k.step()

    k.fast = True                                # to the pair, on the rules alone
    while k.room() != pair:
        k.play_route(routes.get(str(k.room()), []))
        k.next_room()
    k.slow()
    k.run(2)
    k.timing.clear()
    for mv in routes.get(str(pair), []):
        if k.room() != pair:
            break
        k.play(mv)
    beyond = k.room()
    n = restarts(k, 4, select=True)
    c.that("SELECT in a pair's second room: the stage again from its first, everyone in it",
           n == 1 and beyond == k.gate_to(pair) and k.room() == pair
           and k.here() & sum(1 << i for i in k.cast()) == sum(1 << i for i in k.cast()),
           f"{n} restarts, room {beyond + 1} to {k.room() + 1}, Here {k.here():04b}")
    for _ in range(600):
        if not k.r.r("PanT"):
            break
        k.step()
    home = k.play_route(routes.get(str(pair), []))
    n = 0
    for _ in range(sym["DONE_T"] - 4):
        if not k.done():
            break
        n += restarts(k, 1, select=True)
    c.that("not while the room glows: the stage is finished", home and n == 0,
           f"finished {home}, {n} restarts")
    c.that("in frames of 262 lines", not k.timing, f"{k.timing[:3]}")

    e = Title(rom, sym)                          # the endless game: no free tries
    e.run(4)
    e.r.step_frame(select=True)
    e.run(2)
    e.r.step_frame(select=True)
    e.run(2)
    e.start()
    room, clock = e.room(), e.sc("ClockW")
    for _ in range(70):
        e.step(stick="L")
    where = [(e.x(i), e.feet(i)) for i in e.cast()]
    n = restarts(e, 4, select=True)
    for _ in range(4):
        e.step()
    c.that("SELECT in the endless game does nothing: the same stage, nobody moved back, its clock running down",
           e.sc("ModeW") & 0x80 and n == 0 and e.room() == room and [(e.x(i), e.feet(i)) for i in e.cast()] == where
           and e.sc("ClockW") < clock,
           f"Mode {e.sc('ModeW'):02X}, {n} restarts, room {room + 1} to {e.room() + 1}, clock {clock} to {e.sc('ClockW')}")

    print(f"\n{c.n - len(c.fails)} of {c.n} checks pass")
    sys.exit(1 if c.fails else 0)


if __name__ == "__main__":
    main()
