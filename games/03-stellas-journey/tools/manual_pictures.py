#!/usr/bin/env python3
"""Draw the manual's pictures (MANUAL.md) from the cartridge's own frames.

Nothing here is drawn by hand: every picture is a frame the console
sends to the screen, rendered by tools/picture.py, as Games 1 and 2's
manual pictures are. Characters that share a sprite take turns, so a
picture of play merges a few frames, as the eye does on a television.

    python3 tools/manual_pictures.py ROM SYM OUTDIR
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vcs  # noqa: E402
import picture as P  # noqa: E402
from check_journey import Game, Title, Teller  # noqa: E402
from solve import load_routes  # noqa: E402

NAMES = ["a-bigger-world", "in-the-way", "shoulders", "the-stutter", "half-here", "headroom",
         "hold-the-door", "the-edges", "the-question", "the-cost", "three"]


def main():
    rom_path, sym_path, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    rom, sym = open(rom_path, "rb").read(), vcs.symbols(sym_path)

    def save(r, name, frames=1):
        path = os.path.join(out, name + ".png")
        if frames == 1:
            P.save(P.render(P.frame(r)), path)
        else:
            P.shot(r, path, frames=frames)

    # the title, its four games, and the choices
    t = Title(rom, sym)
    t.run(30)
    save(t.r, "title")
    for name in ("title-2p", "title-endless"):
        t.r.step_frame(select=True)
        t.run(10)
        save(t.r, name)

    t = Teller(rom, sym)
    t.run(4)
    t.r.step_frame(stick="D")
    t.run(3)
    save(t.r, "choices")

    # the first page of the story, every row shown
    t = Teller(rom, sym)
    t.run(4)
    t.r.step_frame(fire=True)
    t.run(10 * sym["REVEAL_T"] + 10)
    save(t.r, "story-the-world-had-grown")

    # the opening: Game 2's last picture, held
    g = Game(rom, sym)
    g.run(20)
    save(g.r, "opening", frames=4)

    # the story's clock in its last seconds: the left difficulty switch
    # at A, and the sky pulsing ember (decision #95)
    g = Title(rom, sym)
    g.r.left_a = True
    g.run(4)
    g.start()
    g.poke("ClockW", sym["CLOCK_LOW"] - 4)
    for _ in range(200):
        g.step()
        if sym["EMBER"] in g.sky():
            break
    save(g.r, "clock-low", frames=4)

    # each stage: the view it opens on, and the cast at its start
    routes = load_routes()
    g = Game(rom, sym)
    g.start()
    stage = 0
    while True:
        room = g.room()
        keep = copy.deepcopy(g.r.m), g.r.frame, g.frames    # the view comes down to the
        g.settle_view()                                     # cast; then the console goes back
        save(g.r, f"stage-{stage + 1:02d}-{NAMES[stage]}", frames=6)   # to where the route
        g.r.m, g.r.frame, g.frames = keep                   # begins
        g.play_route(routes.get(str(room), []))
        if not g.done():
            sys.exit(f"manual_pictures: room {room + 1}'s route did not finish it")
        for _ in range(sym["DONE_T"] + 40):        # through the glow
            if g.room() != room and not g.done():
                break
            g.tick()
        stage += 1
        if g.room() == 0:
            break
        for _ in range(30):                        # the view holds on the homes
            g.tick()
        save(g.r, f"stage-{stage + 1:02d}-{NAMES[stage]}-homes", frames=4)
        for _ in range(600):                       # to where the route begins
            if not g.r.r("PanT"):
                break
            g.tick()
    # the world turned over: room 1 again
    g.settle_view()
    save(g.r, "turned-over", frames=6)

    # the closing screen, with a time of 731 seconds (it shows three digits)
    g = Game(rom, sym)
    g.start()
    g.poke("RunLoW", 731 & 255)
    g.poke("RunHiW", 731 >> 8)
    g.poke("FlipW", 0x1F)                    # the last room done, the second
    g.poke("RoomW", sym["NUM_ROOMS"] - 1)    # time through: what comes next is
    g.poke("JobW", sym["JOB_NEXT"])          # the closing (JOB_OUT is the endless
                                             # game's score, or the story's stage again)
    for _ in range(12):
        g.r.step_frame()
    save(g.r, "closing", frames=3)
    print("pictures in", out)


if __name__ == "__main__":
    main()
