# Stella Was Aware design kickoff

**Game 4 of 4 · 32K CDFJ, an ARM beside the 6507 · kickoff 2026-12-02**

This document records what is settled, what is still open, and what to
prototype first, as Game 3's kickoff did. The decisions log,
`docs/decisions.md`, stays the authority. Where this document changes an
earlier decision it says so.

## What the game is

The door Flicker held open at the end of *Stella's Journey* opens onto
colour. The four learn they are in a game, made as an homage. Alex
refuses it and goes on alone, then makes peace with it watching an echo
move as he does. Between frames they find Flicker, steady now. And the
ones nobody holds begin to move on their own, until in the last room
the player lets go and the four finish it themselves (#99).

## Settled

- **The ending: they learn to move themselves** (#99). A character you
  let go repeats what you last did with them; later the companions work
  out what is needed; the last room plays itself once the player lets
  go of the stick.
- **The cartridge: 32K CDFJ** (#101), for the widest reach: every
  Harmony, a Melody board if it is ever boxed, Stella and the play page.
  CDFJ+ only if a measured budget says 32K cannot hold the game.
- **The series' shape stays:** the story, the world turned over, the
  endless game on its clock, the score, two players, SELECT's story
  restart, RESET keeping the choices, the choices with full settings.
- **About twelve rooms in seven acts** (creative-brief.md): colour,
  memory, Alex alone, the echoes, between frames, letting go, aware.
- **Down is no longer fixed** (#103). Four kinds of gravity change,
  mixed through the acts: sideways, split (some fall up), on a clock,
  and water. No second half turned over. Rooms tall (not wide, #108),
  reused turned or flipped; some with two or more homes; ice.
- **In a room that falls sideways the four turn with it, and the sky
  stays at the top of the screen** (#110). They keep their height and
  width in the rules; on screen Stella is long and low on a wall, Alex
  tall and thin.
- **Music in tune, more narration** (#103): CDFJ's three digital voices,
  and text the ARM unpacks.
- **The sky stays banded; night falls** (#104, #106, #107): day with
  clouds drifting, dusk, night with stars, dawn, on a three-minute clock
  of time played, fading from one to the next. It never changes a
  puzzle. The earlier games' rooms return as
  memories and in the closing montage (#104).
- **Four playable characters** (#30). The echoes are scenery, never
  touched.
- **Our source only in the repository** (#102). The CDFJ driver is
  fetched at build time and checked byte for byte.

## How the work splits

The 6507 still draws the picture: on every line it copies bytes the ARM
left for it to the TIA. With fast fetch, `lda #DS0DATA` reads the next
byte of a stream in 2 cycles, so a line can carry a dozen writes.

The ARM does everything else in C: the rules, the characters' minds,
unpacking rooms and text, and filling the streams for the next frame. It
runs while the 6507 waits in vertical blank or overscan.

Two rules come with it, both enforced by `tools/build.sh`:

- **No division in the C code.** The ARM7 has no divide instruction,
  and the compiler's helper is ARM-mode code that the emulators can't
  run. Shifts, tables, or `udiv()` in `src/arm/cdfj.h`.
- **No initialised variables.** The first call sets them, so the
  start-up code stays ours and tiny.

## Open questions

1. **Four bodies on the same lines, none blinking.** The TIA has two
   sprites and three plain blocks (two missiles and the ball, each 8 px
   wide at most, one colour per line shared with a sprite or the
   playfield). Game 3 shared two sprites and made characters at the
   same height take turns. Alex is 16 px wide, so he must be a sprite;
   eyes need a sprite too. Prototype 1 answers this.
2. **The repeat verb's exact rule.** Is it the last few seconds of the
   stick, replayed? The last jump? What a companion does when the room
   has changed under it.
3. **The harness** (#99's open point). Compile the rules' C for the
   computer and check them there, with the 6507's side checked in the
   emulator; or teach `vcs.py` an ARM. I recommend the first: the same
   C, two compilers.
4. **What home becomes** when everything has colour (#31).
5. **Four players and paddles** (#65).
6. **The endless game** (#103): a random room, orientation and
   gravity, proved on the cartridge before it is played, if the solver
   fits the ARM's time.
7. **Bithell Games** before production (#6).

## Prototypes, in order

Each is a small test ROM, built and checked by `make`.

0. **The pipeline.** Our own boot code, headers and linker script; the
   driver fetched; built and run in the play page's emulator, every
   frame 262 lines. *Done 2026-12-02, decision #102.*
1. **Four steady bodies.** Stella, Alex, Marcus and Flicker standing
   level on one floor, each its own colour, each with eyes, none
   blinking, over a full-colour room, under the sky (#104, #106). The
   riskiest piece. Ways to try,
   in order:
   - the ARM writes a kernel per line (CDFJ's fast jumps), moving a
     sprite across the line so it draws two characters;
   - sprites for the two with the most detail, missiles and the ball
     for the others, colours rewritten mid-line;
   - alternate lines for two of them, as a last resort.

   *Done 2026-12-02, decision #105: the second way, on an event kernel
   that writes every register to the cycle. Every character exact in
   210 shuffled frames; eyes close for a frame when no sprite is free.*
2. **A wide room** (#103): space off to the left and right, the
   playfield moving in 4-pixel steps, the characters smoothly. Dropped
   if it doesn't feel right. *Measured 2026-12-02 and dropped, decision
   #108: a scrolled room needs six playfield writes every line and
   leaves the characters no room. Rooms stay mirrored and join edge to
   edge, under one sky.*
3. **The rules on the ARM.** Game 3's walking, jumping, landing,
   bodies blocking and stacks, in C, with gravity a direction from the
   start (#103), checked against Game 3's own traces. It settles
   question 3. *Done 2026-12-02 and 2026-12-03: the port matches the
   ROM on 220,238 frames (and found #109 on the way); the rules never
   learn which way down points, so gravity is a layer around them, walls
   per room, the frame on the screen, and the turn (#110). Split gravity
   is left for the rules' next step: it is a change inside them. The
   first ROM to play them, a room whose floor is a wall, the four
   turned and drawn exactly: 2026-12-06, #111.*
4. **Let go.** A character repeats what you last did with it.
5. **A mind.** A companion finds a route by itself, within the ARM's
   time, measured on the Harmony.
6. **Music and words:** three voices in tune, and narration unpacked
   by the ARM.
7. **Packed rooms**, flipped (not turned, #108), and Games 1 to 3's rooms as
   memories (#104); the budget table starts.

## The budget

32K: the driver 2K, the 6507's bank 4K, the rest (26K) for ARM code,
rooms, narration and sound. Prototype 1's ARM code is 9K. The ARM works
in overscan and in vertical blank, each roughly 80,000 to 100,000
instructions (to confirm on the Harmony); the busiest call is about
64,000 (#105, #106). The
table grows from prototype 7 on, as Game 3's README does for its banks.

## What carries over

- The characters' shapes and sizes, their eyes (#23), and the physics
  Game 3 proved, as C.
- The solver that proved every room (#14, #32, #70), as the
  companions' minds.
- The narration's style, the menu and its thoughts (#90), the clock,
  the score, and the sound's lament resolving (#89).
