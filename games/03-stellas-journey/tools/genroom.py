#!/usr/bin/env python3
"""Build a tall room's data from a list of boxes, and check that what is
drawn is what is solid.

A room is a list of boxes. The playfield is worked out from the boxes,
never written by hand, so the drawing and the collision can't drift
apart (Game 1's rule, decision #35: drawn is solid, both ways).

- A ledge is one-way: you stand on its top and jump up through it. It
  is drawn as the one band its top starts.
- A solid box blocks from every side and is drawn as every band it
  covers.
- Tops and solid bottoms sit on band lines (multiples of 8 du), and
  left and right edges on playfield columns (multiples of 4 px).
- The playfield is mirrored, so the drawing is symmetric. A box whose
  mirror is not also a box draws something that isn't solid, and the
  build fails.
- A home's lamp is its band's colour, so a home's band draws nothing
  but the home. Prototype 1's kernel stores a band's colour at cycle
  38, pixel 46, so in its room ("late_colour") a home's band and the
  band below it also draw nothing left of pixel 48. Game 2 kept to the
  same rule by hand. Prototype 2's kernel stores the colour inside
  horizontal blank, and that rule goes.
- The corruption (prototype 2) is a box nobody stands on. Its bands are
  its colour, so they draw nothing else. It is drawn as static: the
  room's playfield comes in four versions that differ only there, each
  with half the corruption's columns lit, so the brightness holds still
  while the pattern moves.

Heights and widths are read from the assembly source, so a home's
height can't disagree with the character standing on it.

    python3 tools/genroom.py src/proto1.asm src/room1.inc climb [--show]
    python3 tools/genroom.py src/proto2.asm src/room2.inc static [--show]
"""
import random
import re
import sys

BANDS = 32                    # 256 du: 2 2/3 screens of 96 du
NAMES = ["STELLA", "ALEX", "MARCUS", "FLICKER"]

# ---------------------------------------------------------------------
# Prototype 1's room, "the climb". A test room, not a level: rungs 16 du
# apart, alternating a centre ledge and a pair at the sides, with the
# four homes near the top so the opening pan starts on them. One solid
# block (band 17-18) so walking into a wall and bumping a head are
# both exercised. x in pixels, y in du, bottom None for a ledge.
# ---------------------------------------------------------------------
CLIMB = {
    "boxes": {
        "ground": (0, 160, 248, 256),
        "b29": (48, 112, 232, None),
        "b27l": (8, 40, 216, None), "b27r": (120, 152, 216, None),
        "b25": (64, 96, 200, None),
        "b23l": (24, 56, 184, None), "b23r": (104, 136, 184, None),
        "b21": (48, 112, 168, None),
        "b19l": (8, 40, 152, None), "b19r": (120, 152, 152, None),
        "block": (64, 96, 136, 152),
        "b15l": (24, 56, 120, None), "b15r": (104, 136, 120, None),
        "b13": (48, 112, 104, None),
        "b11l": (8, 40, 88, None), "b11r": (120, 152, 88, None),
        "b9": (64, 96, 72, None),
        "b7l": (24, 56, 56, None), "b7r": (104, 136, 56, None),
        "b5": (48, 112, 40, None),
        "b3": (72, 88, 24, None),
        "b1": (48, 112, 8, None),
    },
    # whose home is which ledge: Stella, Alex, Marcus, Flicker
    "homes": ["b5", "b1", "b9", "b3"],
    # (x, the box each starts standing on)
    "spawns": [(20, "ground"), (60, "ground"), (76, "b29"), (120, "ground")],
    # sky luma per band, top to bottom. The characters use lumas 4, 6, 8
    # and E and the platforms A, so the sky keeps to 0 and 2 (#27)
    "sky": [0] * 16 + [2] * 16,
    # Drawn side walls would be lit with the lamps: a home's colour is its
    # whole band's COLUPF. So the screen's edge is the wall, and x is
    # clamped 4 px inside it, as Game 2 clamps when it doesn't wrap.
    "walls": False,
    "late_colour": True,      # prototype 1's kernel: see the rules above
    "corrupt": {},
}

# ---------------------------------------------------------------------
# Prototype 2's room, "the static": the climb with band 14 turned to
# corruption from wall to wall. Below it the climb as before; above it
# the climb to the homes. The only way up is through the static, and
# only Flicker, and whoever rides it, gets through. The rung under the
# static (b15, top 120) and the one over it (b13, top 104) are 16 du
# apart and overlap at x 48-56: Flicker's jump, 16.7 du, carries it
# (and a rider) from one to the other.
# ---------------------------------------------------------------------
STATIC = dict(CLIMB, late_colour=False, corrupt={"c14": (0, 160, 112, 120)})

# ---------------------------------------------------------------------
# Prototype 4: two rooms and a gate between them (DESIGN-KICKOFF.md).
#
# "gate": the room's way out, at its left or right edge, from `top` down
# to the floor (248). It is drawn by the ball at the screen's edge, in
# the four pixels no character reaches, so its bands' playfield must
# leave that column dark. The kernel reads the ball's enable from bit 1
# of PF0, which the TIA ignores, so the gate costs no table of its own.
# "switch": a ledge that holds the gate open while someone stands on
# it. Its band is lit in the colour of whoever stands there, so, like a
# home, its band draws nothing but the switch. `flicker` = only Flicker
# can hold it.
#
# Room 0, "the static, with a gate": prototype 2's room. Its rung b25,
# the centre ledge over the floor's climb, is the switch; the gate is
# at the bottom right.
# Room 1, "beyond": no static. Wide ledges with a gap in the middle and
# a narrow step over each gap, climbing to a lookout at the top, so it
# reads as a different place at a glance (#34: geometry, not colour).
# Its switch, the centre ledge over the floor, answers only to Flicker.
# ---------------------------------------------------------------------
GATE_TOP = 224                # three bands: a stack of all four is 22 du
GATED = dict(STATIC, switch=("b25", False), gate=("right", GATE_TOP))
STATIC["needs"] = ["Flicker"]   # (the game's room 3: only a stack with Flicker crosses the static)
BEYOND = {
    "boxes": {
        "ground": (0, 160, 248, 256),
        "b29l": (24, 64, 232, None), "b29r": (96, 136, 232, None),
        "sw27": (56, 104, 216, None),
        "b25l": (8, 64, 200, None), "b25r": (96, 152, 200, None),
        "b23": (72, 88, 184, None),
        "b21l": (8, 64, 168, None), "b21r": (96, 152, 168, None),
        "b19": (72, 88, 152, None),
        "b17l": (8, 64, 136, None), "b17r": (96, 152, 136, None),
        "b15": (72, 88, 120, None),
        "b13l": (8, 64, 104, None), "b13r": (96, 152, 104, None),
        "b11": (72, 88, 88, None),
        "b9l": (8, 64, 72, None), "b9r": (96, 152, 72, None),
        "b7": (72, 88, 56, None),
        "b5l": (8, 64, 40, None), "b5r": (96, 152, 40, None),
        "b3": (72, 88, 24, None),
        "b1": (40, 120, 8, None),
    },
    "homes": [],
    "spawns": [],
    "sky": [0] * 16 + [2] * 16,
    "walls": False,
    "late_colour": False,
    "corrupt": {},
    "switch": ("sw27", True),
    "gate": ("left", GATE_TOP),
}

# ---------------------------------------------------------------------
# The game's rooms (src/journey.asm).
#
# Room 1, "A Bigger World". Its bottom screen is Game 2's last floor,
# "Where They Meet": the totem, with the three standing home on it,
# which is the picture Game 2 closed on (#15: a game opens where the
# last one closed). "old_homes" are the totem's three ledges, lit in
# their owners' colours while the opening holds. Then the room grows:
# every box in "grown" is left out of the playfield's first version,
# which the opening shows, and drawn in the other three. They are solid
# all along; nobody moves until they are drawn.
#
# What grows is a ladder of 8 du steps, centre and arms by turns, from
# the floor through the totem and on up to a landing and the new homes,
# stacked as a second totem near the top: Alex's, then Marcus's 16 du
# above it, then Stella's 16 above that. Anyone climbs the ladder
# alone; Alex, whose jump is 10 du, can go no higher than his own home.
# Far above, out of reach, are structures nobody can read yet.
# ---------------------------------------------------------------------
def _ladder(bands, skip=()):
    out = {}
    for b in bands:
        if b in skip:
            continue
        if b % 2:                                   # odd bands: the centre
            out[f"l{b}"] = (72, 88, b * 8, None)
        else:                                       # even bands: the arms
            out[f"l{b}a"] = (56, 72, b * 8, None)
            out[f"l{b}b"] = (88, 104, b * 8, None)
    return out


_GROWN = _ladder(range(14, 31), skip=(18, 23, 25, 27))
_GROWN.update({"land_a": (32, 72, 144, None), "land_b": (88, 128, 144, None),   # band 18, a landing
               "home_m": (76, 84, 88, None), "home_s": (76, 84, 72, None),
               "far_a": (16, 64, 24, None), "far_b": (96, 144, 24, None), "far_c": (40, 120, 8, None)})
BIGGER = {
    "boxes": dict({
        "ground": (0, 160, 248, 256),
        "totem_s": (48, 112, 184, None),            # Stella's ledge in Game 2
        "totem_m": (72, 88, 200, None),             # Marcus's
        "totem_a": (72, 88, 216, None),             # Alex's
        "stone_a": (0, 8, 192, None), "stone_b": (152, 160, 192, None),
        "home_a": (72, 88, 104, None),              # band 13: the ladder's top step
    }, **_GROWN),
    "grown": sorted(_GROWN) + ["home_a"],
    "old_homes": ["totem_s", "totem_a", "totem_m"],  # Stella, Alex, Marcus
    "homes": ["home_s", "home_a", "home_m"],
    # the three wake where Game 2 left them: standing home on the totem
    "spawns": [(76, "totem_s"), (72, "totem_a"), (76, "totem_m")],
    "sky": [0] * 16 + [2] * 16,
    "walls": False,
    "late_colour": False,
    "corrupt": {},
}

# ---------------------------------------------------------------------
# Room 3, "Shoulders": Alex and Stella can't get home alone.
#
# Alex's home is a ledge 16 du above a step, and his jump is 10. With
# Stella standing on the step, her head is the stair. (They can swap
# places on the step: if Alex jumps with Stella on his head she drops
# and he lands on hers. The solver found that.)
# Marcus's home is a pair of ledges 8 du above Alex's. He gets there by
# himself: the step, Alex's ledge, his own.
# Stella's is a pair 24 du above Marcus's: from his ledge her jump is
# 3 du short, and from his head, when he is home, it reaches.
#
# `make lessons` proves the two can't do it alone. (The first version
# had Marcus's pair 16 du over the floor, and the solver walked Alex up
# it by himself: step, Marcus's ledge, home, 8 du at a time.)
# ---------------------------------------------------------------------
THREE = {
    "boxes": {
        "ground": (0, 160, 248, 256),
        # the first boost: a shelf 16 du over a step, Alex's way up a head
        "low": (56, 104, 240, None),           # wide enough for Alex and a friend
        "shelf": (32, 128, 224, None),
        # a staircase anyone climbs alone, out to the walls and back in
        "m27_l": (16, 40, 216, None), "m27_r": (120, 144, 216, None),
        "m26_l": (8, 24, 208, None), "m26_r": (136, 152, 208, None),
        "m25_l": (24, 48, 200, None), "m25_r": (112, 136, 200, None),
        "m24_l": (40, 64, 192, None), "m24_r": (96, 120, 192, None),
        "m23_l": (56, 72, 184, None), "m23_r": (88, 104, 184, None),
        "m22": (64, 96, 176, None),
        "m21_l": (40, 64, 168, None), "m21_r": (96, 120, 168, None),
        "m20_l": (16, 40, 160, None), "m20_r": (120, 144, 160, None),
        "land": (16, 144, 152, None),          # short of the walls: a way back down
        # the second, the old room on the landing: Alex's home 16 du over a step
        "step": (72, 88, 144, None),
        "home_a": (72, 88, 128, None),
        "hm_l": (24, 40, 120, None), "hm_r": (120, 136, 120, None),
        "hs_l": (24, 40, 96, None), "hs_r": (120, 136, 96, None),
        "far": (40, 120, 8, None),
    },
    "homes": [("hs_l", "hs_r"), "home_a", ("hm_l", "hm_r")],
    "spawns": [(104, "ground"), (72, "low"), (140, "ground")],    # Stella, Alex, Marcus
    "sky": [0] * 16 + [2] * 16,
    "walls": False,
    "late_colour": False,
    "corrupt": {},
    "alone": ["Stella", "Alex"],                    # who must not be able to get home alone
}

# ---------------------------------------------------------------------
# Room 2, "In the Way". The three start side by side on the floor,
# Alex nearest the way up, so the first step anyone takes finds that
# bodies are solid now (#53).
#
# The way up is a switchback of 8 du steps (Alex's jump is 10), so all
# three can climb it alone, but not past each other: the steps are
# narrow, two of them 16 px (Alex's width), and the one in front is in
# the way. It climbs out to the walls, rests on a landing each side,
# back in to the middle and out again, and in to the top: three
# flights, the whole height of the room, so the view climbs with them
# as room 1 taught.
#
# At the top, Alex's home is a step over the last one, Marcus's 16 du
# above it and Stella's 16 above his, each as narrow as the one who
# stands there: with Alex home, the others go up over his head.
# ---------------------------------------------------------------------
SECOND = {
    "boxes": {
        "ground": (0, 160, 248, 256),
        # the first flight: a pyramid, then out to the walls
        "p30": (48, 112, 240, None), "p29": (56, 104, 232, None), "p28": (64, 96, 224, None),
        "s27_l": (40, 64, 216, None), "s27_r": (96, 120, 216, None),
        "s26_l": (24, 48, 208, None), "s26_r": (112, 136, 208, None),
        "s25_l": (8, 32, 200, None), "s25_r": (128, 152, 200, None),
        "land1_l": (8, 56, 192, None), "land1_r": (104, 152, 192, None),
        # the second: back in to the middle, through a narrow step, and out
        "s23_l": (40, 64, 184, None), "s23_r": (96, 120, 184, None),
        "s22_l": (56, 72, 176, None), "s22_r": (88, 104, 176, None),
        "mid": (64, 96, 168, None),
        "s20_l": (40, 64, 160, None), "s20_r": (96, 120, 160, None),
        "s19_l": (24, 48, 152, None), "s19_r": (112, 136, 152, None),
        "s18_l": (8, 32, 144, None), "s18_r": (128, 152, 144, None),
        "land2_l": (8, 48, 136, None), "land2_r": (112, 152, 136, None),
        # the third: in to the top
        "s16_l": (32, 56, 128, None), "s16_r": (104, 128, 128, None),
        "s15_l": (48, 64, 120, None), "s15_r": (96, 112, 120, None),
        "top": (64, 96, 112, None),
        "home_a": (72, 88, 104, None),
        "home_m": (76, 84, 88, None),
        "home_s": (76, 84, 72, None),
        "far": (40, 120, 8, None),
    },
    "homes": ["home_s", "home_a", "home_m"],
    "spawns": [(8, "ground"), (32, "ground"), (20, "ground")],   # Stella, Alex, Marcus
    "sky": [0] * 16 + [2] * 16,
    "walls": False,
    "late_colour": False,
    "corrupt": {},
}

# ---------------------------------------------------------------------
# Room 4, "The Stutter": the static, met without Flicker.
#
# The static is a sea along the bottom of the room, wall to wall. Fall
# in and you are back at your last lamp: where you started, or your
# home once you have stood on it. Nothing is lost by it, so the first
# fall is the lesson.
#
# The three start on a wide shelf. Marcus's home is a step up from it,
# and Stella's is at the top of the room, a long climb. (If she goes
# home first and then down to help Alex, the static takes her straight
# back up to it: a lamp is the last home stood on.) Alex's is under it, 16 du over a lower platform: he needs
# Stella's head there (his jump is 10), and from under the shelf there
# is no way back up, 48 du. So whoever lends Alex a head walks off the
# platform into the static, on purpose, and is back on the shelf.
#
# The lower platform is wider than the shelf, so walking off the
# shelf's end lands on it. Alex can't steer from there onto his home as
# he falls: it is 40 px in from the shelf's end and only 24 du under
# it, and he falls that in less time than he walks it. (`make lessons`
# proves he can't get home alone by the solver's moves, and that nobody
# finishes the room with the static switched off; tools/check_journey.py
# tries the steering.)
# ---------------------------------------------------------------------
STUTTER = {
    "boxes": {
        "ground": (0, 160, 248, 256),
        "low": (16, 144, 224, None),
        "home_a": (72, 88, 208, None),
        "shelf": (32, 128, 176, None),
        "hm_l": (32, 48, 168, None), "hm_r": (112, 128, 168, None),
        # Stella's climb, from Marcus's home to the top of the room
        "s19_l": (48, 64, 152, None), "s19_r": (96, 112, 152, None),
        "s18_l": (24, 40, 144, None), "s18_r": (120, 136, 144, None),
        "s17_l": (8, 24, 136, None), "s17_r": (136, 152, 136, None),
        "s15_l": (16, 48, 120, None), "s15_r": (112, 144, 120, None),
        "s13_l": (48, 72, 104, None), "s13_r": (88, 112, 104, None),
        "s12": (64, 96, 96, None),
        "hs_l": (32, 48, 80, None), "hs_r": (112, 128, 80, None),
        "far": (40, 120, 8, None),
    },
    "homes": [("hs_l", "hs_r"), "home_a", ("hm_l", "hm_r")],
    # Stella, Alex, Marcus. Bodies block (room 2), so the two who go down
    # start at the ends, each with a clear way off
    "spawns": [(52, "shelf"), (96, "shelf"), (72, "shelf")],
    "sky": [0] * 16 + [2] * 16,
    "walls": False,
    "late_colour": False,
    "corrupt": {"c30": (0, 160, 240, 248)},
    "alone": ["Alex"],
    "static": True,             # can't be finished with the static switched off
    "clock": 20,
}

# ---------------------------------------------------------------------
# Room 5, "Half Here": Flicker, met. It walks through the static to meet
# them, and whoever stands on it goes through too.
#
# The three start on the floor. Over the middle of the room hangs a
# strip of static, and Flicker waits on the ledge above it, in view from
# the start. The homes are above the strip, and the only way up goes
# through it: from the launch ledge to the ledge under the strip, then
# to the ledge over it (16 du each, Flicker's jump). Anyone else who
# jumps into the strip is back at their lamp, so the first try is the
# lesson, as in room 4.
#
# The floor's climb is 16 du steps, so Stella and Marcus get to the
# launch by themselves and Alex, whose jump is 10, rides Flicker or a
# friend's head (room 3). Nothing hangs over the way up, so Flicker can
# carry as many as it likes: room 6 is where height matters.
# ---------------------------------------------------------------------
HALF = {
    "boxes": {
        "ground": (0, 160, 248, 256),
        "s30_l": (16, 48, 240, None), "s30_r": (112, 144, 240, None),
        "s28": (56, 104, 224, None),
        "s26_l": (16, 48, 208, None), "s26_r": (112, 144, 208, None),
        "launch": (56, 104, 192, None),
        "under": (64, 96, 176, None),           # in the strip: only a stack stays here
        "over": (64, 96, 160, None),            # Flicker's ledge, over the strip
        "ha_l": (40, 56, 152, None), "ha_r": (104, 120, 152, None),
        "hm_l": (16, 40, 144, None), "hm_r": (120, 144, 144, None),
        "hf": (64, 96, 136, None),
        "hs_l": (40, 56, 128, None), "hs_r": (104, 120, 128, None),
        "far": (40, 120, 8, None),
    },
    "homes": [("hs_l", "hs_r"), ("ha_l", "ha_r"), ("hm_l", "hm_r"), "hf"],
    "spawns": [(8, "ground"), (24, "ground"), (48, "ground"), (77, "over")],   # S, A, M, F
    "sky": [0] * 16 + [2] * 16,
    "walls": False,
    "late_colour": False,
    "corrupt": {"c21": (48, 112, 168, 176)},
    "needs": ["Flicker"],
    "clock": 30,
}

# ---------------------------------------------------------------------
# Room 6, "Headroom": the stack's outline has to fit the gap.
#
# A band of static runs wall to wall over the floor, and the only way up
# is Flicker's stack: from the floor to the launch step, and from the
# step up through the static to the walkway (16 du each, Flicker's
# jump). Over the step hangs a solid ceiling with 16 du of room under
# it, so a stack taller than 16 bumps it and falls back (decision #78).
# Flicker is 4 du, Stella 9, Marcus 6, Alex 3: Flicker carries Stella
# and Alex (16), or Alex and Marcus (13), never Stella and Marcus (19),
# never all three. So it is two trips at least, and the player has to
# sort them by height.
#
# The walkway stops short of the walls, so Flicker can step off an end
# to the floor and go back for the others. Its ends rise to a ladder of
# homes on each side (a home is both ledges of a mirrored pair). The ceiling is narrower than the
# walkway, so a stack climbing a ladder is 24 px clear of it: a rider
# can't hang over the ceiling while Flicker falls past it.
# ---------------------------------------------------------------------
HEADROOM = {
    "boxes": {
        "ground": (0, 160, 248, 256),
        "launch": (64, 96, 232, None),
        "walk": (16, 144, 216, None),
        "ceiling": (56, 104, 192, 200),
        "up_l": (8, 32, 200, None), "up_r": (128, 152, 200, None),
        "s24_l": (8, 24, 192, None), "s24_r": (136, 152, 192, None),
        "ha_l": (24, 40, 184, None), "ha_r": (120, 136, 184, None),
        "s22_l": (8, 24, 176, None), "s22_r": (136, 152, 176, None),
        "hm_l": (24, 40, 168, None), "hm_r": (120, 136, 168, None),
        "s20_l": (8, 24, 160, None), "s20_r": (136, 152, 160, None),
        "hs_l": (24, 40, 152, None), "hs_r": (120, 136, 152, None),
        "s18_l": (8, 24, 144, None), "s18_r": (136, 152, 144, None),
        "hf_l": (24, 40, 136, None), "hf_r": (120, 136, 136, None),
        "far": (40, 120, 8, None),
    },
    "homes": [("hs_l", "hs_r"), ("ha_l", "ha_r"), ("hm_l", "hm_r"), ("hf_l", "hf_r")],
    "spawns": [(8, "ground"), (24, "ground"), (48, "ground"), (108, "ground")],   # S, A, M, F
    "sky": [0] * 16 + [2] * 16,
    "walls": False,
    "late_colour": False,
    "corrupt": {"c26": (0, 160, 208, 216)},
    "needs": ["Flicker"],
    "clock": 48,
}

# ---------------------------------------------------------------------
# A room with a dead end in it, for the solver's own check
# (tools/check_solver.py). It is not in the game. Two solid blocks 40 du
# high with a pit between them, and the homes on a ledge over the pit.
# Anyone who walks off a block's inner edge is in the pit for good: the
# tallest tower the three can make there still jumps 10 du short.
# ---------------------------------------------------------------------
TRAP = {
    "boxes": {
        "ground": (0, 160, 248, 256),
        "left": (0, 64, 208, 248), "right": (96, 160, 208, 248),
        "home_a": (72, 88, 200, None),
        "home_m": (76, 84, 184, None),
        "home_s": (76, 84, 168, None),
    },
    "homes": ["home_s", "home_a", "home_m"],
    "spawns": [(8, "left"), (40, "left"), (104, "right")],
    "sky": [0] * 16 + [2] * 16,
    "walls": False,
    "late_colour": False,
    "corrupt": {},
}

# ---------------------------------------------------------------------
# Room 7, "Hold the Door": a stage of two rooms joined by a gate. Two
# rooms that follow each other and both have a gate are one stage: the
# gate joins them, the cast starts in the first, and the homes are in
# the second. Everyone home at once finishes it, so all four must end up
# through the gate.
#
# Each room has a switch on top of a stepped pyramid, and either holds
# the gate open while someone stands on it. Anyone can hold either: a
# switch only Flicker holds is room 8's. So one holds the first switch
# while the others go through, one of them holds the second, the one
# left behind follows, and then they all climb a ladder of 8 du steps
# home.
# ---------------------------------------------------------------------
_PYRAMID = {"ground": (0, 160, 248, 256),
            "p30": (48, 112, 240, None), "p29": (56, 104, 232, None), "p28": (64, 96, 224, None),
            "sw": (72, 88, 216, None)}
GATE_A = {
    "boxes": dict(_PYRAMID),
    "homes": [],
    "spawns": [(8, "ground"), (32, "ground"), (20, "ground"), (52, "ground")],
    "sky": [0] * 16 + [2] * 16,
    "walls": False,
    "late_colour": False,
    "corrupt": {},
    "switch": ("sw", False),
    "gate": ("right", GATE_TOP),
}
GATE_B = {
    "boxes": dict(_PYRAMID, **{
        "l26a": (56, 72, 208, None), "l26b": (88, 104, 208, None), "home_a": (72, 88, 200, None),
        "l24a": (56, 72, 192, None), "l24b": (88, 104, 192, None), "home_m": (76, 84, 184, None),
        "l22a": (56, 72, 176, None), "l22b": (88, 104, 176, None), "home_s": (76, 84, 168, None),
        "l20a": (56, 72, 160, None), "l20b": (88, 104, 160, None), "home_f": (76, 84, 152, None),
    }),
    "homes": ["home_s", "home_a", "home_m", "home_f"],
    "spawns": [],
    "sky": [0] * 16 + [2] * 16,
    "walls": False,
    "late_colour": False,
    "corrupt": {},
    "switch": ("sw", False),
    "gate": ("left", GATE_TOP),
}

# ---------------------------------------------------------------------
# Room 8, "The Edges": Flicker's own switch. A stage of two rooms, as
# room 7, but the second room's switch answers only to Flicker. So the
# last one through needs Flicker on the far side holding the door, and
# whoever holds the first switch must not be Flicker (or must trade
# places with someone who comes back for it).
#
# The first room's switch tops a taller pyramid than room 7's, and high
# over it, out of reach of any stack, is a lattice of ledges: the
# structures of light nobody can read yet. The stage opens with the
# view on them, and comes down to the cast. In the second, Flicker's
# switch tops a pyramid, and from it a V of steps opens outwards and up
# to the homes.
# ---------------------------------------------------------------------
_LATTICE = {"e1_l": (24, 40, 8, None), "e1_r": (120, 136, 8, None),
            "e3_l": (48, 64, 24, None), "e3_r": (96, 112, 24, None),
            "e5_l": (16, 32, 40, None), "e5_r": (128, 144, 40, None), "e5_c": (72, 88, 40, None),
            "e7_l": (40, 56, 56, None), "e7_r": (104, 120, 56, None),
            "e9": (64, 96, 72, None)}
EDGES_A = {
    "boxes": dict(_LATTICE, **{
        "ground": (0, 160, 248, 256),
        "p30": (40, 120, 240, None), "p29": (48, 112, 232, None), "p28": (56, 104, 224, None),
        "p27": (64, 96, 216, None), "sw": (72, 88, 208, None),
    }),
    "pan_top": 0,               # the stage opens on the lattice, then the view comes down
    "homes": [],
    "spawns": [(8, "ground"), (24, "ground"), (48, "ground"), (124, "ground")],   # S, A, M, F
    "sky": [0] * 16 + [2] * 16,
    "walls": False,
    "late_colour": False,
    "corrupt": {},
    "switch": ("sw", False),
    "gate": ("right", GATE_TOP),
    "needs": ["Flicker"],       # the far switch is Flicker's: without it, the last one can't follow
}
EDGES_B = {
    "boxes": {
        "ground": (0, 160, 248, 256),
        "p30": (48, 112, 240, None), "p29": (56, 104, 232, None), "p28": (64, 96, 224, None),
        "sw": (72, 88, 216, None),
        "v26_l": (56, 72, 208, None), "v26_r": (88, 104, 208, None),
        "v25_l": (40, 56, 200, None), "v25_r": (104, 120, 200, None),
        "v24_l": (24, 40, 192, None), "v24_r": (120, 136, 192, None),
        "ha_l": (8, 24, 184, None), "ha_r": (136, 152, 184, None),
        "v22_l": (24, 40, 176, None), "v22_r": (120, 136, 176, None),
        "hm_l": (40, 56, 168, None), "hm_r": (104, 120, 168, None),
        "v20_l": (24, 40, 160, None), "v20_r": (120, 136, 160, None),
        "hs_l": (8, 24, 152, None), "hs_r": (136, 152, 152, None),
        "v18_l": (24, 40, 144, None), "v18_r": (120, 136, 144, None),
        "hf_l": (40, 56, 136, None), "hf_r": (104, 120, 136, None),
    },
    "homes": [("hs_l", "hs_r"), ("ha_l", "ha_r"), ("hm_l", "hm_r"), ("hf_l", "hf_r")],
    "spawns": [],
    "sky": [0] * 16 + [2] * 16,
    "walls": False,
    "late_colour": False,
    "corrupt": {},
    "switch": ("sw", True),
    "gate": ("left", GATE_TOP),
}

# ---------------------------------------------------------------------
# Room 9, "The Question": everything together. Heads, a gate, and the
# static.
#
# In the first room the switch is 24 du over the pyramid's top step,
# higher than anyone jumps (Stella 21, Marcus and Flicker 16, Alex 10),
# so whoever holds it needs a friend's head to get there. In the second
# a band of static runs wall to wall over the floor, and the switch,
# anyone's, is under it. The homes are over it, and only Flicker's stack
# crosses: from the switch up 16 du to a step inside the static, and up
# 16 more to a deck clear of it. A ladder of 8 du steps climbs on from
# the deck to the homes.
# ---------------------------------------------------------------------
QUESTION_A = {
    "boxes": {
        "ground": (0, 160, 248, 256),
        "p30": (40, 120, 240, None), "p29": (48, 112, 232, None), "p28": (56, 104, 224, None),
        "sw": (72, 88, 200, None),
    },
    "homes": [],
    "spawns": [(8, "ground"), (24, "ground"), (48, "ground"), (124, "ground")],   # S, A, M, F
    "sky": [0] * 16 + [2] * 16,
    "walls": False,
    "late_colour": False,
    "corrupt": {},
    "switch": ("sw", False),
    "gate": ("right", GATE_TOP),
    "needs": ["Flicker"],       # only its stack crosses the static
}
QUESTION_B = {
    "boxes": {
        "ground": (0, 160, 248, 256),
        "p30": (48, 112, 240, None), "p29": (56, 104, 232, None), "p28": (64, 96, 224, None),
        "sw": (72, 88, 216, None),
        "launch": (56, 104, 200, None),
        "deck": (40, 120, 184, None),
        "r22_l": (24, 40, 176, None), "r22_r": (120, 136, 176, None),
        "ha_l": (8, 24, 168, None), "ha_r": (136, 152, 168, None),
        "r20_l": (24, 40, 160, None), "r20_r": (120, 136, 160, None),
        "hm_l": (40, 56, 152, None), "hm_r": (104, 120, 152, None),
        "r18_l": (24, 40, 144, None), "r18_r": (120, 136, 144, None),
        "hs_l": (8, 24, 136, None), "hs_r": (136, 152, 136, None),
        "r16_l": (24, 40, 128, None), "r16_r": (120, 136, 128, None),
        "hf_l": (40, 56, 120, None), "hf_r": (104, 120, 120, None),
    },
    "homes": [("hs_l", "hs_r"), ("ha_l", "ha_r"), ("hm_l", "hm_r"), ("hf_l", "hf_r")],
    "spawns": [],
    "sky": [0] * 16 + [2] * 16,
    "walls": False,
    "late_colour": False,
    "corrupt": {"c24": (0, 160, 192, 200)},
    "switch": ("sw", False),
    "gate": ("left", GATE_TOP),
}

# ---------------------------------------------------------------------
# Room 10, "The Cost": four, then three. The last gate stays open only
# while Flicker holds its switch, and the switch is inside the static,
# where nobody else can stand. The second room has no switch, so
# nobody can hold the door for Flicker from that side, and only three
# homes. Three walk out; the stage is finished with them home, and
# Flicker still holding the door (decision #82). The checks prove
# Flicker can't follow.
#
# The first room: Flicker's switch on a pyramid, with a box of static
# over it. The second: a stepped ziggurat whose three top tiers are the
# homes, Stella's at the top.
# ---------------------------------------------------------------------
COST_A = {
    "boxes": {
        "ground": (0, 160, 248, 256),
        "p30": (48, 112, 240, None), "p29": (56, 104, 232, None), "p28": (64, 96, 224, None),
        "sw": (72, 88, 216, None),
    },
    "homes": [],
    "spawns": [(8, "ground"), (24, "ground"), (48, "ground"), (124, "ground")],   # S, A, M, F
    "sky": [0] * 16 + [2] * 16,
    "walls": False,
    "late_colour": False,
    "corrupt": {"c25": (64, 96, 200, 216)},
    "switch": ("sw", True),
    "gate": ("right", GATE_TOP),
    "needs": ["Flicker"],       # only Flicker opens the last gate
}
COST_B = {
    "boxes": {
        "ground": (0, 160, 248, 256),
        "t30": (16, 144, 240, None), "t29": (24, 136, 232, None), "t28": (32, 128, 224, None),
        "t27": (40, 120, 216, None),
        "home_a": (48, 112, 208, None), "home_m": (56, 104, 200, None), "home_s": (64, 96, 192, None),
    },
    "homes": ["home_s", "home_a", "home_m"],
    "spawns": [],
    "sky": [0] * 16 + [2] * 16,
    "walls": False,
    "late_colour": False,
    "corrupt": {},
    "gate": ("left", GATE_TOP),
}

# ---------------------------------------------------------------------
# The epilogue, "Three": the three without Flicker. A band of static
# hangs in the middle of the room, under a small ziggurat of their
# three homes, and under it is the step a stack once jumped from,
# straight up through it. Now it leads only into the wall. The way is
# round by the stairs at the sides. The static's band can't hold a step,
# so the stairs have a gap of 16 du there, and Alex (who jumps 10) needs
# a friend's head to cross it.
# ---------------------------------------------------------------------
THREE_ALONE = {
    "boxes": {
        "ground": (0, 160, 248, 256),
        "launch": (64, 96, 224, None),
        "s30_l": (8, 24, 240, None), "s30_r": (136, 152, 240, None),
        "s29_l": (24, 40, 232, None), "s29_r": (120, 136, 232, None),
        "s28_l": (8, 24, 224, None), "s28_r": (136, 152, 224, None),
        "s27_l": (8, 40, 216, None), "s27_r": (120, 152, 216, None),   # room for Alex beside a friend
        "land_l": (24, 56, 200, None), "land_r": (104, 136, 200, None),
        "home_a": (56, 104, 192, None), "home_m": (64, 96, 184, None), "home_s": (72, 88, 176, None),
    },
    "homes": ["home_s", "home_a", "home_m"],
    "spawns": [(52, "ground"), (72, "ground"), (100, "ground")],   # S, A, M
    "sky": [0] * 16 + [2] * 16,
    "walls": False,
    "late_colour": False,
    "corrupt": {"c26": (40, 120, 208, 216)},
    "alone": ["Alex"],          # the gap in the stairs is 16 du, and he jumps 10
    "clock": 20,
}

# The endless game: the least a stage's clock is ever set to, in seconds
# of 64 frames (a stage of two rooms: its first room's). The solver's
# route has to fit in three quarters of it (tools/check_journey.py).
BIGGER["clock"] = 20
SECOND["clock"] = 22
THREE["clock"] = 24
STATIC["clock"] = 26
GATE_A["clock"] = 32
EDGES_A["clock"] = 36
QUESTION_A["clock"] = 40
COST_A["clock"] = 24

ROOMS = {"climb": CLIMB, "static": STATIC, "half": HALF, "gated": GATED, "beyond": BEYOND, "bigger": BIGGER,
         "second": SECOND, "three": THREE, "stutter": STUTTER, "headroom": HEADROOM, "trap": TRAP, "gate_a": GATE_A, "gate_b": GATE_B,
         "edges_a": EDGES_A, "edges_b": EDGES_B,
         "question_a": QUESTION_A, "question_b": QUESTION_B,
         "cost_a": COST_A, "cost_b": COST_B,
         "three_alone": THREE_ALONE}


def consts(asm_path):
    txt = open(asm_path).read()
    out = {}
    for name in NAMES:
        for kind in ("H", "W"):
            m = re.search(rf"^{name}_{kind}\s*=\s*(\d+)", txt, re.M)
            if not m:
                sys.exit(f"genroom: {name}_{kind} not found in {asm_path}")
            out[(name, kind)] = int(m.group(1))
    return out


def columns(x0, x1):
    """The left-half playfield columns (0-19, 4 px each) a span covers,
    either side of the mirror line."""
    cols = set()
    for px in range(x0, x1):
        cols.add(px // 4 if px < 80 else 19 - (px - 80) // 4)
    return cols


def build(room, c):
    boxes = room["boxes"]
    draw = [set() for _ in range(BANDS)]          # columns drawn, per band
    for name, (x0, x1, top, bot) in boxes.items():
        assert x0 % 4 == 0 and x1 % 4 == 0 and 0 <= x0 < x1 <= 160, f"{name}: x not on a column"
        assert top % 8 == 0, f"{name}: top {top} not on a band line"
        if bot is None:
            bands = [top // 8]
        else:
            assert bot % 8 == 0 and bot > top, f"{name}: bottom {bot} not on a band line"
            bands = range(top // 8, bot // 8)
        for b in bands:
            draw[b] |= columns(x0, x1)

    static = [set() for _ in range(BANDS)]        # corruption columns, per band
    cor = room["corrupt"]
    for name, (x0, x1, top, bot) in cor.items():
        assert x0 % 4 == 0 and x1 % 4 == 0 and top % 8 == 0 and bot % 8 == 0, name
        for b in range(top // 8, bot // 8):
            assert not draw[b], f"{name}: band {b} is the corruption's colour, and draws boxes too"
            static[b] |= columns(x0, x1)
            covered = set()
            for x0b, x1b, tb, bb in cor.values():
                if tb // 8 <= b < bb // 8:
                    covered |= set(range(x0b, x1b))
            for col in static[b]:
                for px in list(range(col * 4, col * 4 + 4)) + list(range(156 - col * 4, 160 - col * 4)):
                    assert px in covered, f"band {b}: static at pixel {px} with no corruption there"

    # drawn is solid: every pixel the mirrored playfield shows must be in
    # some box covering that band (the walls are the clamp, not a box)
    for b in range(BANDS):
        covered = set()
        for name, (x0, x1, top, bot) in boxes.items():
            hit = top // 8 == b if bot is None else top // 8 <= b < bot // 8
            if hit:
                covered |= set(range(x0, x1))
        for col in draw[b]:
            for px in list(range(col * 4, col * 4 + 4)) + list(range(156 - col * 4, 160 - col * 4)):
                assert px in covered, f"band {b}: pixel {px} is drawn but no box is solid there"

    def home_box(name):
        """A home is a ledge, or a pair of them at one height (the
        playfield is mirrored, so a home off the centre has a twin).
        Its box runs from the left of one to the right of the other:
        nobody can stand in the gap between them."""
        if isinstance(name, str):
            return boxes[name]
        (a0, a1, t, _), (b0, b1, tb, _) = boxes[name[0]], boxes[name[1]]
        assert t == tb, f"{name}: a home's two ledges are not at one height"
        return min(a0, b0), max(a1, b1), t, None

    def home_cols(name):
        names = [name] if isinstance(name, str) else name
        return set().union(*(columns(boxes[n][0], boxes[n][1]) for n in names))

    for name in room["homes"]:
        x0, x1, t, _ = home_box(name)
        hb = t // 8
        if draw[hb] != home_cols(name):
            sys.exit(f"genroom: band {hb} is {name}'s lamp, and draws more than {name}")
        if static[hb]:
            sys.exit(f"genroom: band {hb} is both a lamp and corruption")
        if room["late_colour"]:
            for b in (hb, hb + 1):
                if b < BANDS and any(col < 12 for col in draw[b]):
                    sys.exit(f"genroom: band {b} is a home's lamp band (or just below one) and "
                             f"draws left of pixel 48, where the colour changes late")

    sw = room.get("switch")
    if sw:
        x0, x1, t, _ = boxes[sw[0]]
        if draw[t // 8] != columns(x0, x1) or static[t // 8]:
            sys.exit(f"genroom: band {t // 8} is the switch's, and draws more than {sw[0]}")
    gate = room.get("gate")
    gate_bands = []
    if gate:
        side, gtop = gate
        assert gtop % 8 == 0 and side in ("left", "right")
        gate_bands = list(range(gtop // 8, 31))
        for b in gate_bands:
            if 0 in draw[b] or static[b]:
                sys.exit(f"genroom: band {b} draws the screen's edge, where the gate is")
            if sw and b == boxes[sw[0]][2] // 8:
                sys.exit(f"genroom: band {b} is the switch's colour, and the gate's")
            if b in [home_box(h)[2] // 8 for h in room["homes"]]:
                sys.exit(f"genroom: band {b} is a lamp, and the gate's")

    grown = set(room.get("grown", ()))
    before = [set() for _ in range(BANDS)]         # the playfield before the room grows
    for name, (x0, x1, top, bot) in boxes.items():
        if name not in grown:
            for b in ([top // 8] if bot is None else range(top // 8, bot // 8)):
                before[b] |= columns(x0, x1)
    for name in room.get("old_homes", ()):
        x0, x1, t, _ = boxes[name]
        if before[t // 8] != columns(x0, x1):
            sys.exit(f"genroom: band {t // 8} is {name}'s lamp in the opening, and draws more")
    variants = 4 if (cor or grown or room.get("four")) else 1
    pf0, pf1, pf2 = [], [], []
    for v in range(variants):
        for b in range(BANDS):
            cols = set(before[b] if grown and v == 0 else draw[b])
            if static[b]:                         # half the static's columns lit
                lit = sorted(static[b])
                cols |= set(random.Random(b * 4 + v).sample(lit, len(lit) // 2))
            if room["walls"]:
                cols.add(0)
            pf0.append(sum(1 << (4 + k) for k in range(4) if k in cols)
                       | (2 if b in gate_bands else 0))   # the ball: the gate
            pf1.append(sum(1 << (7 - (k - 4)) for k in range(4, 12) if k in cols))
            pf2.append(sum(1 << (k - 12) for k in range(12, 20) if k in cols))

    order = sorted(boxes, key=lambda n: (boxes[n][2], boxes[n][0]))
    idx = {n: i for i, n in enumerate(order)}
    top = [boxes[n][2] for n in order]
    bot = [min(boxes[n][3], 255) if boxes[n][3] is not None else boxes[n][2] for n in order]
    left = [boxes[n][0] for n in order]
    right = [boxes[n][1] for n in order]
    band_start = [sum(1 for t in top if t < 8 * b) for b in range(BANDS + 1)]
    # solids that can block sideways or bump a head: the ground can do
    # neither (nobody is ever below it), so it is left out of the list
    solids = [idx[n] for n in order if boxes[n][3] is not None and boxes[n][3] < 256]

    homes = []
    for ci, name in enumerate(room["homes"]):
        x0, x1, t, _ = home_box(name)
        homes.append((t - c[(NAMES[ci], "H")], x0, x1, t // 8))
    spawns = []
    for ci, (x, name) in enumerate(room["spawns"]):
        x0, x1, t, _ = boxes[name]
        w = c[(NAMES[ci], "W")]
        assert x0 <= x and x + w <= x1, f"{NAMES[ci]} does not start on {name}"
        spawns.append((x, t - c[(NAMES[ci], "H")]))
    corrupt = [cor[n] for n in sorted(cor, key=lambda n: cor[n][2])]
    cor_bands = sorted({b for b in range(BANDS) if static[b]})
    swt = None
    if sw:
        x0, x1, t, _ = boxes[sw[0]]
        swt = (t, x0, x1, t // 8, 1 if sw[1] else 0)
    return dict(pf=(pf0, pf1, pf2), sky=room["sky"], top=top, bot=bot, left=left,
                right=right, band_start=band_start, solids=solids, homes=homes,
                spawns=spawns, draw=draw, static=static, variants=variants,
                corrupt=corrupt, cor_bands=cor_bands, switch=swt, gate=gate,
                gate_bands=gate_bands, **({k_: room[k_] for k_ in ("pan_top", "clock") if k_ in room}),
                static_lesson=room.get("static", False),
                old_bands=[boxes[n][2] // 8 for n in room.get("old_homes", ())])


def row(label, vals, fmt="{:d}"):
    out = []
    for i in range(0, len(vals), 16):
        chunk = ",".join(fmt.format(v) for v in vals[i:i + 16])
        out.append(f"{label if i == 0 else '':<12}.byte {chunk}")
    return "\n".join(out)


def emit(r, path, split=None):
    pf0, pf1, pf2 = r["pf"]
    h = "${:02X}"
    lines = [
        "; Generated by tools/genroom.py from its room list. Do not edit:",
        "; change the boxes there and rebuild.",
        f"ROOM_NB = {len(r['top'])}",
        f"ROOM_VARIANTS = {r['variants']}    ; versions of the playfield, 32 bands each",
        row("RoomPF0:", pf0, h), row("RoomPF1:", pf1, h), row("RoomPF2:", pf2, h),
        row("RoomSky:", r["sky"], h),
        "; boxes, in order of top (the landing search walks them in this order)",
        row("BoxTop:", r["top"]), row("BoxBot:", r["bot"]),
        row("BoxL:", r["left"]), row("BoxR:", r["right"]),
        "; BandStart[b]: the first box whose top is in band b or below",
        row("BandStart:", r["band_start"]),
        row("SolidList:", r["solids"] + [255]),
        "; the solids' highest top and lowest bottom: a character outside them",
        "; can't walk into one",
        f"SOLID_TOP = {min((r['top'][i] for i in r['solids']), default=255)}",
        f"SOLID_BOT = {max((r['bot'][i] for i in r['solids']), default=0)}",
        "; homes: the CharY a character stands at, the ledge's x extent, its band",
        row("HomeY:", [hm[0] for hm in r["homes"]]),
        row("HomeL:", [hm[1] for hm in r["homes"]]),
        row("HomeR:", [hm[2] for hm in r["homes"]]),
        row("HomeBand:", [hm[3] for hm in r["homes"]]),
        row("SpawnX:", [s[0] for s in r["spawns"]]),
        row("SpawnY:", [s[1] for s in r["spawns"]]),
    ]
    if r["corrupt"]:
        cz = r["corrupt"]
        lines += [
            "; the corruption: boxes nobody stands on, and the bands it colours",
            f"COR_N = {len(cz)}",
            f"COR_TOP = {min(b[2] for b in cz)}    ; the highest top and lowest bottom:",
            f"COR_BOT = {max(b[3] for b in cz)}    ; a character outside them can't touch it",
            row("CorTop:", [b[2] for b in cz]), row("CorBot:", [b[3] for b in cz]),
            row("CorL:", [b[0] for b in cz]), row("CorR:", [b[1] for b in cz]),
            row("CorBands:", r["cor_bands"] + [255]),
        ]
    lines.append("")
    if not split:
        open(path, "w").write("\n".join(lines))
        return
    # Split in two for a cartridge whose physics runs in another bank
    # from the drawing (prototype 3): the tables only physics reads go
    # to `split`, and the drawing's tables and every constant stay.
    logic = ("BoxTop:", "BoxBot:", "BoxL:", "BoxR:", "BandStart:", "SolidList:",
             "HomeY:", "HomeL:", "HomeR:", "CorTop:", "CorBot:", "CorL:", "CorR:")
    kern, phys = [], []
    for ln in lines:
        (phys if ln.startswith(logic) else kern).append(ln)
    open(path, "w").write("\n".join(kern))
    open(split, "w").write("\n".join(lines[:2] + phys + [""]))


BLOCKS_A_BANK = 5              # what fits in a drawing bank beside the drawing loop
RULES_BANKS = (1, 4)           # the banks the rules run in, a group of rooms each (decision #85)


def rules_groups(rs, n):
    """Split the rooms into `n` runs, one for each rules bank, at the
    seams between stages (two rooms joined by a gate share a bank: a
    gate changes the room but not the bank), so the largest run's
    tables are as small as they can be."""
    cost = [33 + len(r["solids"]) + 1 + 4 * len(r["top"]) for r in rs]
    gated = [bool(r["gate"]) for r in rs]
    seams, i = [], 0                               # where a stage begins
    while i < len(rs):
        seams.append(i)
        i += 2 if i + 1 < len(rs) and gated[i] and gated[i + 1] else 1
    best = None
    def splits(at, left):
        if left == 0:
            yield []
            return
        for j in (q for q in seams if q > at):
            for rest in splits(j, left - 1):
                yield [j] + rest
    for cut in splits(0, n - 1):
        edges = [0] + cut + [len(rs)]
        worst = max(sum(cost[a:b]) for a, b in zip(edges, edges[1:]))
        if best is None or worst < best[0]:
            best = (worst, edges)
    edges = best[1]
    return [g for g, (a, b) in enumerate(zip(edges, edges[1:])) for _ in range(a, b)]


# THE SKY (decision #91): Game 2's dawn, faltering. Game 2's sky grew
# lighter act by act, the hour before dawn (#57). Game 3 opens on Game
# 2's last picture, under its last sky, and the dawn that was coming
# holds for a while, then falters as the world does: the light pulls
# back down to the horizon, stage by stage, until in the last stages it
# is nearly black. Each is the bottom screen's twelve bands, zenith
# first, as Game 2's ramps are; above them a tall room's sky is black.
# Lumas 0-8, as Game 2's: A is the platforms' (#27).
DAWN = [
    [0, 0, 2, 4, 6, 6, 8, 8, 8, 8, 8, 8],       # Game 2's Act 4, its summit
    [0, 0, 2, 4, 6, 6, 8, 8, 8, 8, 8, 8],
    [0, 0, 2, 4, 6, 6, 8, 8, 8, 8, 8, 8],
    [0, 0, 2, 2, 4, 4, 6, 6, 8, 8, 8, 8],       # the world stutters: Act 3's
    [0, 0, 2, 2, 2, 4, 4, 6, 6, 8, 8, 8],       # Act 2's
    [0, 0, 0, 2, 2, 2, 4, 4, 6, 6, 8, 8],       # Act 1's
    [0, 0, 0, 0, 2, 2, 2, 4, 4, 6, 6, 6],
    [0, 0, 0, 0, 0, 2, 2, 2, 4, 4, 4, 4],
    [0, 0, 0, 0, 0, 0, 0, 2, 2, 2, 2, 2],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2],       # the last: nearly black
]


def stage_of(rs):
    """Each room's stage: a room, or two joined by a gate."""
    gated = [bool(r["gate"]) for r in rs]
    out, i, s = [], 0, 0
    while i < len(rs):
        n = 2 if i + 1 < len(rs) and gated[i] and gated[i + 1] else 1
        out += [s] * n
        i, s = i + n, s + 1
    return out


def dawn_sky(stage):
    return [0] * 20 + DAWN[min(stage, len(DAWN) - 1)]


def emit_world(rs, kpath, ppath, pack=False, banks=None, rules=None):
    """Prototype 4: several rooms, the drawing's tables in bank 0 and
    physics' in bank 1. Each room's playfield is a block of its own,
    page aligned, laid out as prototype 3's one room was: four versions
    of PF0, then PF1, a half page on, then PF2, a page on, then the sky,
    so one page number finds all of a room's tables. A room without the
    static has its one version four times. Boxes are one list, room
    after room; each room has its own BandStart and solids, which the
    game copies into the Superchip when it enters the room, so physics
    reads them as fast as prototype 3 read its one room's."""
    h = "${:02X}"
    k = ["; Generated by tools/genroom.py from its room lists. Do not edit:",
         "; change the boxes there and rebuild.",
         f"ROOM_NB = {len(rs[0]['top'])}    ; room 0's boxes (the earlier checks' room)",
         f"NUM_ROOMS = {len(rs)}"]
    # A block is four versions of a playfield and a sky. A room with
    # static needs a block: its four versions. A room without needs one
    # version (two, if it grows), so with `pack` (the game) such rooms
    # share a block, each a version of it, and the game shows a room's
    # own version (RoomSlot) where a static room shows all four in turn.
    # Without `pack` (prototype 4) a plain room is its block's four
    # versions, all the same.
    # Each version of a block has a sky of its own (a page and a half on,
    # 32 bytes a version): the drawing points at the one its version is
    # (RoomPtrs), so rooms sharing a block keep their own skies. The
    # game (`banks`) has the dawn's skies; the prototypes, each room's.
    if banks:
        rs = [dict(r, sky=dawn_sky(st)) for r, st in zip(rs, stage_of(rs))]
    blocks, where = [], []                         # where[i] = (block, slot or None)
    for i, r in enumerate(rs):
        pf = r["pf"]
        if r["corrupt"] or not pack:
            v = [[t[q * 32:(q + 1) * 32] for t in pf] for q in range(r["variants"])]
            blocks.append({"v": (v * 4)[:4], "skies": [r["sky"]] * 4})
            where.append((len(blocks) - 1, None))
            continue
        vs = [[t[q * 32:(q + 1) * 32] for t in pf] for q in range(2 if r["variants"] == 4 else 1)]
        b = next((b for b in blocks if b.get("open") and len(b["v"]) + len(vs) <= 4), None)
        if b is None:
            b = {"v": [], "skies": [], "open": True}
            blocks.append(b)
        where.append((blocks.index(b), len(b["v"]) + len(vs) - 1))   # its last version: grown
        b["v"] += vs
        b["skies"] += [r["sky"]] * len(vs)
    if banks and len(blocks) > BLOCKS_A_BANK:
        # A block's skies run to its end, so the one a drawing bank ends
        # on is the one whose skies cost: bank 2 ends on the block with
        # the fewest (room 0's stays first: the opening grows it)
        small = min(range(1, len(blocks)), key=lambda n: (len(blocks[n]["skies"]), n))
        others = [n for n in range(1, len(blocks)) if n != small]
        order = [0] + others[:BLOCKS_A_BANK - 2] + [small] + others[BLOCKS_A_BANK - 2:]
        new_of = {o: k_ for k_, o in enumerate(order)}
        blocks = [blocks[o] for o in order]
        where = [(new_of[n], q) for n, q in where]
    empty = [[0] * 32] * 3
    # `banks` (the game): the blocks go to the drawing banks, 2 then 3,
    # each in a file of its own, and this file keeps only what bank 0
    # reads. Without it (prototype 4) they are all here, in bank 0.
    outs = [k] if not banks else [["; Generated by tools/genroom.py: this drawing bank's blocks. Do not edit."]
                                  for _ in banks]
    if banks:
        assert len(blocks) <= BLOCKS_A_BANK * len(banks), f"{len(blocks)} blocks: more than the drawing banks hold"
    for n, b in enumerate(blocks):
        o = outs[n // BLOCKS_A_BANK] if banks else k
        v = (b["v"] + [empty] * 4)[:4]
        o += [f"        ALIGN 256"] + [row(f"Block{n}PF{t}:", [x for q in v for x in q[t]], h) for t in range(3)]
        o += [row(f"Block{n}Sky:", [x for sk in b["skies"] for x in sk], h)]
    room_bank = [2 + n // BLOCKS_A_BANK if banks else 0 for n, _ in where]
    for i, (n, _) in enumerate(where):
        k += [f"Room{i}PF0 = Block{n}PF0", f"Room{i}PF1 = Block{n}PF1",
              f"Room{i}PF2 = Block{n}PF2", f"Room{i}Sky = Block{n}Sky"]
    k += ["RoomPF0 = Room0PF0", "RoomSky = Room0Sky", f"ROOM0_BANK = {room_bank[0]}"]
    # (for tools/check_journey.py: the rooms whose static is the way back
    # to a lamp, used on purpose, and not a wall. An equate: no ROM)
    k += [f"BACK_ROOMS = {sum(1 << i for i, r in enumerate(rs) if r.get('static_lesson'))}"]
    if pack:
        assert where[0] == (0, 1) or rs[0]["variants"] == 1, "room 0 grows into version 1"
    # `rules` (the game): the rules run in more than one bank, the same
    # code at the same addresses in each, and each bank has the boxes of
    # a group of rooms (decision #85). A room's boxes are numbered from
    # its group's first, so each group has 255 of its own. Every group's
    # tables are padded to the longest's, so whatever follows them is at
    # the same address in every bank.
    paths = [ppath] + list(rules or [])
    group = rules_groups(rs, len(paths)) if rules else [0] * len(rs)
    if rules:                                      # the gates' code is in the last
        assert all(group[i] == len(paths) - 1 for i, r in enumerate(rs) if r["gate"]), \
            "a room with a gate has its rules in bank 1, which has the title in the gates' place (decision #93)"
        assert group[0] == 0, "room 0, the title's, has its rules in bank 1, with the title"
    gs = [{"tops": [], "bots": [], "lefts": [], "rights": [], "bands": [], "sols": [], "base": 0}
          for _ in paths]
    band_at, sol_at = [], []
    for r, gi in zip(rs, group):
        g = gs[gi]
        base = g["base"]
        band_at.append(len(g["bands"]))
        sol_at.append(len(g["sols"]))
        g["bands"] += [v + base for v in r["band_start"]]
        g["sols"] += [v + base for v in r["solids"]] + [255]
        g["tops"] += r["top"]; g["bots"] += r["bot"]; g["lefts"] += r["left"]; g["rights"] += r["right"]
        g["base"] += len(r["top"])
    for g in gs:
        assert g["base"] < 255 and len(g["sols"]) < 256 and (banks or len(g["bands"]) < 256), \
            "a rules bank's boxes are numbered in a byte"
    most = {t: max(len(g[t]) for g in gs) for t in ("tops", "bands", "sols")}
    padded = lambda g, t, n: g[t] + [0] * (most[n] - len(g[t]))
    BANDS, BOXES = object(), object()              # where each bank's own tables go
    def bank_tables(g, what):
        if what is BANDS:
            return [row("BandStarts:", padded(g, "bands", "bands")),
                    row("SolidsAll:", padded(g, "sols", "sols"))]
        return [row("BoxTop:", padded(g, "tops", "tops")), row("BoxBot:", padded(g, "bots", "tops")),
                row("BoxL:", padded(g, "lefts", "tops")), row("BoxR:", padded(g, "rights", "tops"))]
    p = ["; Generated by tools/genroom.py from its room lists. Do not edit:",
         "; change the boxes there and rebuild.",
         "; each room's BandStart (33 bytes) and solids (then 255), room after",
         "; room" + (" (this rules bank's rooms)" if rules else ""),
         BANDS]
    # What is read only when a room is entered: in the game (`banks`) it
    # is bank 0's, with the code that enters a room, so the rules' bank
    # keeps only what the rules read every frame. In prototype 4 it is
    # all in the rules' bank.
    ld = k if banks else p
    ld += ["; where each room's solids begin in SolidsAll", row("SolidsAt:", sol_at)]
    if banks:
        ld += ["; where each room's BandStart is, for the pointer physics reads it by",
               "BandPLo:    .byte " + ",".join(f"<(BandStarts+{v})" for v in band_at),
               "BandPHi:    .byte " + ",".join(f">(BandStarts+{v})" for v in band_at)]
    solids = [(r["top"][j], r["bot"][j]) for r in rs for j in r["solids"]]
    p += ["; boxes, room after room, each room's in order of top",
          BOXES,
          "; every room's solids' highest top and lowest bottom",
          f"SOLID_TOP = {min((t for t, _ in solids), default=255)}",
          f"SOLID_BOT = {max((b for _, b in solids), default=0)}",
          f"MAX_SOLIDS = {max(len(r['solids']) for r in rs)}"]
    r0 = rs[0]
    pad = lambda v: (list(v) + [0, 0, 0, 0])[:4]   # a cast of fewer than four
    p += ["; homes, in room 0: the CharY a character stands at, the ledge's x extent, its band",
          row("HomeY:", pad(hm[0] for hm in r0["homes"])),
          row("HomeL:", pad(hm[1] for hm in r0["homes"])),
          row("HomeR:", pad(hm[2] for hm in r0["homes"]))]
    k += [row("HomeBand:", pad(hm[3] for hm in r0["homes"])),
          row("SpawnX:", pad(s_[0] for s_ in r0["spawns"])),
          row("SpawnY:", pad(s_[1] for s_ in r0["spawns"]))]
    if r0["old_bands"]:
        k += ["; the opening: Game 2's homes, lit until the room grows",
              row("OldBand:", r0["old_bands"])]
        if not banks:
            p += [row("OldBand1:", r0["old_bands"])]
    # every room's homes, spawns and where its opening pan starts (the
    # game copies a room's homes into the Superchip when it loads it)
    pad255 = lambda v: (list(v) + [255] * 4)[:4]   # no home: band 255, which is skipped
    hs = lambda k_, f=pad: [v for r in rs for v in f(hm[k_] for hm in r["homes"])]
    ld += ["; every room's homes and spawns, four to a room, and the view its",
          "; opening pan starts from (its homes, or as near as the room lets it)",
          row("HomeYs:", hs(0)), row("HomeLs:", hs(1)), row("HomeRs:", hs(2)),
          row("HomeBands:", hs(3, pad255)),
          row("SpawnXs:", [v for r in rs for v in pad(s_[0] for s_ in r["spawns"])]),
          row("SpawnYs:", [v for r in rs for v in pad(s_[1] for s_ in r["spawns"])]),
          row("PanTops:", [r["pan_top"] if "pan_top" in r else
                           max(0, min(160, min([hm[3] * 8 for hm in r["homes"]] or [200]) - 40)) for r in rs]),
          "; who is in each room's cast: a bit each, one for every spawn",
          row("RoomCast:", [(1 << len(r["spawns"])) - 1 for r in rs])]
    assert all(len(r["corrupt"]) <= 1 for r in rs), "one box of static to a room, so far"
    nocor = (0, 0, 255, 0)                         # no static: a box nothing touches
    cors = [(r["corrupt"] or [nocor])[0] for r in rs]
    ld += ["; each room's static: its top, bottom, left and right (copied into",
          "; the Superchip with the room's homes)",
          row("CorTops:", [b[2] for b in cors]), row("CorBots:", [b[3] for b in cors]),
          row("CorLs:", [b[0] for b in cors]), row("CorRs:", [min(b[1], 255) for b in cors])]
    cz = r0["corrupt"] or [(0, 0, 255, 0)]         # no static: a box nothing touches
    p += ["; the corruption, in room 0: boxes nobody stands on",
          f"COR_N = {len(cz)}",
          f"COR_TOP = {min(b[2] for b in cz)}",
          f"COR_BOT = {max(b[3] for b in cz)}",
          row("CorTop:", [b[2] for b in cz]), row("CorBot:", [b[3] for b in cz]),
          row("CorL:", [b[0] for b in cz]), row("CorR:", [b[1] for b in cz])]
    sp = []
    sp_at = []
    for i, r in enumerate(rs):
        sp_at.append(len(sp))
        own = set(r["cor_bands"]) | {hm[3] for hm in r["homes"]}
        if r["switch"]:
            own.add(r["switch"][3])
        sp += sorted(own) + [255]
    ld += ["; each room's coloured bands (static, switch, homes), then 255: what",
          "; turns grey again when the room is left",
          "SpecialBands: .byte " + ",".join(map(str, sp)),
          "SpecialAt:  .byte " + ",".join(map(str, sp_at))]
    ld += ["; each room's static bands, then 255 (room after room)",
          "CorBands:   .byte " + ",".join(str(v) for r in rs for v in r["cor_bands"] + [255]),
          "CorBandsAt: .byte " + ",".join(str(sum(len(q["cor_bands"]) + 1 for q in rs[:i]))
                                          for i in range(len(rs)))]
    nosw = (0, 0, 0, 255, 0)                       # no switch: nobody's feet are at y 0
    sws = [r["switch"] or nosw for r in rs]
    gates = [r["gate"] for r in rs]
    gate_to = [255] * len(rs)
    i = 0
    while i < len(rs) - 1:
        if gates[i] and gates[i + 1]:
            gate_to[i], gate_to[i + 1] = i + 1, i
            i += 2
        else:
            i += 1
    # (in the game, bank 3's, with MarkLamps, the one routine that reads
    # them: decision #81)
    (outs[-1] if banks else p).extend(
         ["; each room's switch: the feet's y on it, its x extent, its band,",
          "; and 1 if only Flicker holds it",
          "; (a room without one: band 255, which the game skips)",
          row("SwTop:", [w[0] for w in sws]), row("SwL:", [w[1] for w in sws]),
          row("SwR:", [w[2] for w in sws]), row("SwBand:", [w[3] for w in sws]),
          row("SwFlick:", [w[4] for w in sws]),
          "; who must be home for each room to be finished: a bit for each",
          "; character with a home there (a room without homes: all four)",
          row("DoneMask:", [(1 << len(r["homes"])) - 1 if r["homes"] else 15 for r in rs])])
    p += ["; each room's gate: 1 on the right, 0 on the left",
          row("GateSide:", [1 if g and g[0] == "right" else 0 for g in gates]),
          f"GATE_TOP = {next((g[1] for g in gates if g), 224)}",
          "; the room each room's gate leads to (255: no gate). Two rooms that",
          "; follow each other and both have a gate are joined by it",
          row("GateTo:", gate_to)]
    ld += ["; the ball's x for each room's gate (SetHorizPos's x: the TIA draws",
           "; the ball two pixels right of it, so 154 is pixel 156 and 158 pixel 0)",
           row("GateBallX:", [154 if g and g[0] == "right" else 158 for g in gates]),
           "RoomHiTbl1: .byte " + ",".join(f">Room{i}PF0" for i in range(len(rs))),
           "; the version of its block a room without static shows ($FF: static)",
           row("RoomSlot:", [255 if q is None else q for _, q in where]),
           "; the bank a room's block is in",
           row("RoomBank:", room_bank)]
    if rules:
        ld += ["; the bank a room's rules run in, with its boxes (decision #85)",
               row("RulesBank:", [RULES_BANKS[gi] for gi in group]),
               f"ROOM0_RULES = {RULES_BANKS[group[0]]}"]
    if banks:
        ld += ["; GateTo again, for bank 0: the room a gate was come through from",
               row("GateTo0:", gate_to)]
        # the endless game deals stages: a room, or two joined by a gate.
        # Each has a least time on its clock, in seconds ("clock"), which
        # tools/check_journey.py holds the solver's route to
        first = [i for i in range(len(rs)) if gate_to[i] == 255 or gate_to[i] > i]
        ld += ["; the endless game: each stage's first room, and the least its",
               "; clock is ever set to, in seconds",
               f"NUM_STAGES = {len(first)}",
               row("StageRooms:", first),
               row("StageClock:", [rs[i].get("clock", 45) for i in first])]
    assert len({g[1] for g in gates if g}) <= 1, "every gate the same height"
    k.append("")
    p.append("")
    open(kpath, "w").write("\n".join(k))
    for path, g in zip(paths, gs):
        open(path, "w").write("\n".join(x for q in p for x in (bank_tables(g, q) if q is BANDS or q is BOXES else [q])))
    if banks:
        for path, o in zip(banks, outs):
            open(path, "w").write("\n".join(o + [""]))


def show(r, walls):
    for b in range(BANDS):
        cols = r["draw"][b] | ({0} if walls else set())
        left = "".join("#" if k in cols else ":" if k in r["static"][b] else "."
                       for k in range(20))
        print(f"{b:2d} {left}{left[::-1]}")


if __name__ == "__main__":
    if "--world" in sys.argv:
        # genroom.py ASM KERN.inc PHYS.inc --world ROOM ROOM... [--pack] [--banks B2.inc B3.inc]
        #            [--rules P4.inc] [--show]
        c = consts(sys.argv[1])
        def after(flag):                         # the words after a flag, up to the next flag
            out = []
            for a in sys.argv[sys.argv.index(flag) + 1:]:
                if a.startswith("--"):
                    break
                out.append(a)
            return out
        names = after("--world")
        rs = [build(ROOMS[n], c) for n in names]
        banks = after("--banks") if "--banks" in sys.argv else None
        rules = after("--rules") if "--rules" in sys.argv else None
        emit_world(rs, sys.argv[2], sys.argv[3], pack="--pack" in sys.argv, banks=banks, rules=rules)
        if "--show" in sys.argv:
            for n, r in zip(names, rs):
                print(n)
                show(r, ROOMS[n]["walls"])
        sys.exit(0)
    c = consts(sys.argv[1])
    room = ROOMS[sys.argv[3]]
    r = build(room, c)
    split = sys.argv[sys.argv.index("--split") + 1] if "--split" in sys.argv else None
    emit(r, sys.argv[2], split)
    if "--show" in sys.argv:
        show(r, room["walls"])
