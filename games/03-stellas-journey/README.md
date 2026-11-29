# Stella's Journey

**Game 3 of 4 · 16K ROM · F6 bankswitching with the Superchip (F6SC)**

The world grows taller and wider as it begins to fail. Rooms climb out of
sight, and gates join them side by side. The trio gain no new abilities. What
is new is touch: they block each other, and stand on each other. Corruption,
static where platforms should be, is the series' first antagonist force. A
character who touches it goes back to the last lamp they reached. Partway
through, the trio meets **Flicker**, a fragile circle that exists only every
other frame. Flicker can carry a friend through the corruption. The game ends
with Flicker holding the way open while the player walks the others out.

- **Theme:** purpose & entropy — "Meaning wasn't about reaching an end, but in how you moved through the journey."
- **Scope:** 12-15 levels, 4 characters (Flicker joins mid-game — see decisions.md #3)
- **Key mechanics:** tall rooms that scroll up and down, joined sideways by gates; corruption that sends one character back to their last lamp; riding Flicker through it; flicker as design element (decisions.md #65)
- **Bodies bump** (decisions.md #53): characters block each other sideways for the first time, taught by an early room and the eyes reacting — the awareness arc's step from sight to touch
- **Dramatic turn:** the series' first true loss — see decisions.md #11

**Status:** design and prototypes. Nothing playable yet but test ROMs.
Start with [`DESIGN-KICKOFF.md`](DESIGN-KICKOFF.md).

## Prototype 1: the tall room (done)

A room two and two-thirds screens tall, a view that scrolls a du at a
time, and Stella, Alex, Marcus and Flicker drawn with the TIA's two
sprites. See decision #61 for what it found.

```
make            # both prototypes and all their checks (about a minute)
make pictures   # build/pictures: the hold, the pan, the cast
make room       # the room, drawn as text
```

Play `build/proto1.bin` in Stella. Left and right walk, fire jumps,
down and fire changes character, RESET starts again. The opening holds
on the homes at the top, then pans down to the cast; fire skips the
hold. There is no goal yet: the homes light up, and nothing happens
when everyone is home.

## Prototype 4: a gate and a switch (done)

Prototype 3 in two rooms. Room 0 is the static room. Room 1, "beyond",
is new: wide ledges with a gap in the middle, climbing to a lookout.
They join at the floor: room 0's right edge, room 1's left. See
decision #67.

- **The gate** is a thin grey column at the edge. Shut, it is steady
  and the edge is a wall. Open, it blinks, and walking into it takes
  you, or Flicker's whole stack, to the other room.
- **A switch** holds the gate open while someone stands on it, and
  lights in their colour. Room 0's is the centre ledge over the floor's
  climb. Room 1's, over its floor, answers only to Flicker.
- **Everything stays as it was left.** Anyone left behind is exactly
  where they were when you come back, and a friend left on a switch
  keeps the gate open from the other side.
- **Down and fire** takes the next character wherever it is, and the
  view goes to its room.

Play `build/proto4.bin` in Stella. Climb Marcus to room 0's switch
(three rungs up from the floor, in the middle), then take Stella and
walk her right along the floor.

Prototype 4 also fixes a drawing error in prototypes 1 to 3. Every
character was drawn 3 pixels right of where its body is (Alex 4). The
harness's picture of the chip had the same error, so its checks never
caught it. Gopher2600 and a second emulator did.

## Prototype 3: bodies that block (done)

Prototype 2 with bodies solid sideways (decision #53). Walk into a
friend and you stop at their edge. Nobody pushes. A stack with Flicker
in it stops as one when any member reaches someone outside it.
Standing on a head, and jumping up past a friend to land on their
head, work as before. See decision #66.

Play `build/proto3.bin` in Stella. On the floor, walk anyone into
anyone; hold DOWN and press fire to change who you hold.

To find the frame time, the rules moved to bank 1 and the three lines
of vertical sync now do work. `make` runs all three prototypes'
checks on this ROM.

## Prototype 2: through the static (done)

Prototype 1's room with a band of corruption across it: gold static
that sends anyone who touches it back to their last lamp. Only Flicker
gets through, and anyone in a stack with Flicker: stand on Flicker,
or carry it, and you go too. A stack with Flicker in it walks and
jumps as one; only its top can jump off. See decision #63.

Play `build/proto2.bin` in Stella. To get through: climb to the rung
just under the static (the one with gaps either side), put someone on
Flicker's head, and jump with Flicker from the rung's inner end.

| File | What it is |
| --- | --- |
| `src/proto1.asm` | The test ROM: 16K, F6 with the Superchip, all in bank 0 |
| `src/room1.inc` | The room, made by `tools/genroom.py` |
| `tools/genroom.py` | Makes a room from a list of boxes and fails if what is drawn isn't solid |
| `tools/vcs.py` | A headless 2600, Game 2's CPU with F6 and the Superchip added |
| `tools/picture.py` | Pictures replayed from the ROM's TIA writes |
| `tools/check_proto1.py` | The checks: timing, the stack, the view, every character drawn exactly |
| `src/proto2.asm` | Prototype 2: the static, riding, stacks that move as one |
| `src/room2.inc` | Its room, made by `tools/genroom.py` (four versions of the playfield) |
| `tools/check_proto2.py` | Prototype 2's own checks, and a soak of stacks |
| `src/proto3.asm` | Prototype 3: bodies that block; drawing in bank 0, the rules in bank 1 |
| `src/room3.inc`, `src/room3p.inc` | Its room, split: what the drawing reads, what physics reads |
| `tools/check_proto3.py` | Prototype 3's own checks, and a soak of crowds |
| `src/proto4.asm` | Prototype 4: two rooms, a gate and a switch |
| `src/world4.inc`, `src/world4p.inc` | Its two rooms, split as prototype 3's room is |
| `tools/check_proto4.py` | Prototype 4's own checks, and a soak across both rooms |
