# Stella Was Together

**Game 2 of 4 · 8K ROM · F8 bankswitching**

Stella and Alex meet **Marcus** (blue square — fits where the others can't; see
[decisions.md #21](../../docs/decisions.md)). Three characters, cooperation
puzzles, and a spatial toolkit that grows across the game.

- **Theme:** connection & difference — "Not every challenge could be overcome alone."
- **Scope:** 11 floors of a single climbed tower, then the same 11 upside down; 3 characters, narration between floors.
- **Spatial ladder (decision #18):** **wrap → portal → world-swap**, wrap always-on.
  Acts: 1 = wrap, 2 = portal, 3 = world-swap, 4 = finale (composes them).

## Status (2026-12-02): release candidate 3

- **v1.0-rc3** is on the series page and the play page:
  `downloads/stella-was-together-v1.0-rc3.bin`, built from this source
  (decision #98). It is rc2 with the choices, Flicker's dot and SELECT's
  restart (below). Not yet played on hardware or by a second person.

### SELECT starts a floor over

- **SELECT, in the story game, starts the floor over** (decision #97),
  as the clock running out does: the first world, everyone back, the
  clock set again from the switch, the climb's time still counting.
  The endless game ignores it. Bank 0 had 1 byte free, so it rides on
  the annex's sound job, the one bank 1 call every frame of play (20
  bytes there). `make headless` checks the story and the endless game.

## Status (2026-12-01): the choices, for release candidate 3

- **The choices** (decision #90): push the joystick on the title for
  the series' first menu. The game (one player, two players, endless
  with one or two, or JUST READ), the sound on or off, and the clock
  (as the left difficulty switch has it, or the other way). Fire
  begins. The switches still work, and RESET keeps every choice.
- **The menu notices:** CHOICES. NOBODY MENTIONED CHOICES. sits above
  the rows, a thought of Stella's, as Game 3's and 4's menus will
  have theirs.
- **JUST READ** pages through Stella's eleven thoughts and returns to
  the title, with no floor played. The manual has them in order too,
  in the spoilers.
- **Flicker's dot** (decision #91): under the story's number, as Game
  1's blue square was under its, a small purple dot that is there every
  other frame: Game 3's newcomer. Not under the endless game's.
- **Room:** bank 0 has 1 byte free, bank 1 22.
- **Checks:** 15 new ones (`the_choices` and `flickers_dot` in
  `tools/headless.py`).
- **Released** as rc3 on 2026-12-02, with SELECT's restart added.
- **Keys in Stella:** F2 resets (Fn+F2 on a Mac laptop), F1 is SELECT,
  F5 and F6 the left difficulty switch. Push the joystick on the title
  for the choices.

## Status (2026-11-29): release candidate 2, the tower turned over

- **v1.0-rc2** is on the series page:
  `downloads/stella-was-together-v1.0-rc2.bin`, built from this source.
  Not yet played on hardware or by a second person: two players,
  endless, the music, the turned-over floors and the floor 1-9
  walkthroughs want a hand check.
- **The world turns over** (decision #75), as Game 1's does. After the
  last narration the eleven floors come again upside down, with no
  narration between them, then the last line once more and the score:
  one time for both ways up. Only the picture turns. The rules, the
  homes and the joystick are the same, so every floor's proof holds
  either way up. The endless game throws for which way up each floor
  arrives.
- **How:** one byte, `Flip` ($7F or 0), in the place of a loop bound
  that was always 2. The kernel reads its twelve bands from the last
  to the first and exclusive-ors its line count with `Flip` for the
  sprites' rows. No memory was added.
- **Found on the way, and fixed:**
  - Every character was drawn 3 pixels right of its own box (the fault
    Games 1 and 3 had, decision #67). `SetHorizPos` allows for it now.
    Alex, double width, is still one pixel right.
  - In two players, the second character to use the shared sprite was
    drawn 6 pixels left of the first. Its mid-frame positioning is two
    cycles quicker than `SetHorizPos`, and nothing allowed for that.
  - The first line of the picture showed the first band being loaded.
    It is a blank line now.
  - The kernel fetched a band past the end of its tables on the last
    line. Turned over, that read 255 bytes on, which for floor 10's
    rift was two bytes from the bank switch. It no longer fetches.
  - A world swap with a character at the right edge ran 263 lines,
    in rc1 too: the swap paints the sky in vertical blank, 102 cycles
    more than there were. The sprites' fine shift (HMOVE) moved to the
    kernel's first line and the sky painter got a loop for each world.
    The same frame now has 110 cycles to spare.
- **Room:** bank 0 has 15 bytes free, bank 1 805. The stack still has
  3 bytes to spare.
- **Keys in Stella:** F2 starts or resets (Fn+F2 on a Mac laptop). To
  see the turn without playing eleven floors, play the endless game:
  SELECT twice on the title, then fire.

## Earlier (2026-11-27): release candidate 1

- **v1.0-rc1** was the first build on the series page.

## Earlier (2026-11-27): the manual

- **The manual** (decision #59): [`MANUAL.md`](MANUAL.md) and the
  printable booklet [`manual/manual.html`](manual/manual.html), in Game
  1's form: the story, the cast, the tower's tricks, every floor, the
  sky, the music, the switches, how it links to Game 1, "Made the 8K
  way", how it was made, then Behind the Design and a walkthrough
  printed upside down.
- **`make pictures`** draws its 28 pictures from the ROM's own frames
  (`tools/manual_pictures.py`).
- The harness now plays Marcus's way home on floor 10 (from Stella's
  head; the bare ledge is too far), so both Act 4 walkthroughs are
  played in the ROM.

## Earlier (2026-11-27): two voices

- **Music** (decision #58): Game 1's lament on channel 1, note for
  note, with a low root held under each phrase on channel 0. The
  effects share channel 0 and give the bass back when they finish.
- **Home notes:** Marcus Eb, Stella G, Alex Bb. Each arrival home
  sounds its owner's note; the last plays all three, then the chord
  on both voices.
- **Jumps are pitched by who jumped:** Alex high, Stella middle,
  Marcus low.
- Title, narration and score are silent. No new RAM; bank 0 has 71
  bytes free, bank 1 805.

## Earlier (2026-11-27): the sky climbs with them

- **Per-act skies** (decision #57): one grey ramp per act, each
  brighter than the last. Act 1's black zenith ("dusk", Stella
  thinks) gives way to a dawn sky at the summit with a strip of dark
  overhead. The manual's story for it is drafted in #57. World B still
  reads its act's ramp backwards, and its ground bands stay black so
  dim Marcus never vanishes.
- **Fixed:** world B's sky has been blue ($72-$7A), not grey, since
  world B arrived: `SwapWorld` painted it with a stale `Temp`.
- `make picture` adds `sky-act1..4.png` and the world-B pair.

## Earlier (2026-11-27): the finale — floor 11, "Where They Meet"

- **Floor 11, "Where They Meet"** (decision #56), the last floor:
  floor 1's totem upside down, true only in world A. Everyone swaps
  into world B, takes the door up to a walkway that exists only there,
  and swaps back down together onto one stone at the seam. Then the
  order is forced: Stella leaps from Alex's head, Alex leaps home
  alone, and Marcus comes last, by Alex's head at home. The harness
  plays that order in the ROM; the solver proves the rest.

## Earlier (2026-11-27): Act 4 begins — floor 10, "The Seam"

- **Floor 10, "The Seam"** (decision #54): the wrap, the doors and
  the swap meet at the screen's edge. Doors stand only in world B,
  every home is in world B, and Alex reaches his only by swapping from
  Stella's head where world A's ledge runs through the rift. Proved by
  the solver and played in the ROM by the harness.
- The solver now requires one finishing world for all three, and lets
  friends boost from wherever doors and swaps take them.
- Fixed a vertical-blank overrun on floor 5 with two players (also in
  the previous build): ClampBoxes visits only solid boxes.
- The solver now steers in the air (decision #55): the stick is read
  every frame, mid-jump too, and the old solver held one direction, so
  its "can't" proofs weren't safe. Floors 1-10 re-prove under it. Floor
  10 now proves a finishing order (Alex, then Marcus, then Stella, home
  alone) in place of "two solo finishers".
- The sky painter moved to the bank-1 annex: bank 0 has 255 bytes free
  for the finale.

## Earlier (2026-11-26): two players, endless, every frame 262 lines

- **One or two players** (decisions #44, #47). SELECT on the title
  steps the count (and, since #52, the endless game), shown as the
  cast: Stella alone, or Stella with Alex beside her. Power-on is the
  story with one player, and RESET keeps the choice.
  Two players start on Stella and Alex, one per joystick, and
  DOWN+Fire takes the character nobody holds. One player is unchanged.
- **Two-player sprites:** the mid-frame hop is back, so whichever pair
  separates vertically shares P1 and everyone draws solid (70% of
  two-player play frames in the soak). When all three stand level, the
  frame alternates the two that share P1, as one-player mode always
  does.
- **Every frame is 262 lines**: play in both modes (physics and what
  follows it now run in overscan, which was idle; #47), and the title,
  narration and every screen change (#48). The harness now fails the
  build on any frame that isn't.
- **`make headless`** (decision #45) plays all ten floors, soaks one-
  and two-player play in random input, checks the stack against the
  variables (4 bytes spare) and checks the two-player rules.
  **`make ram`** adds which screens touch each RAM variable.
  **`make picture`** renders the title and play frames from the ROM's
  own TIA writes into `build/pictures/`.
- **Fixed earlier today** (decision #46): the stack ran one byte into
  the variables and blacked out the sky at the end of every floor
  (very likely the flashing), and the untimed sky was four luma steps
  too dark.
- **Bank 0 had 387 bytes free** (169 after floor 10; bank 1 has about 1.3K): the waking
  opening's phases and the sound moved to bank 1 (decision #51).
- **Endless and the run clock** (decision #52): SELECT steps through
  one player, two, endless one, endless two (an ember title sky). The
  endless game draws floors at random against a clock that tightens
  from 45 seconds to 12; the score screen shows floors and time
  (`14 312`), and the story ends on its run time.
- **Fixed** (decision #49): with two players the free character drew
  solid in its dim colour (dim Marcus vanished on dark ground), and a
  held Alex sharing a sprite turned a dark wrong hue. In play every
  character now draws in its own colour; the eyes say who is free.

**Next:**
1. ~~Reclaim RAM~~ done (decision #46).
2. ~~Two players~~ done (decision #47). Not yet tried on hardware
   or in an emulator with two people.
3. ~~Every frame 262 lines~~ done (decisions #47, #48).
4. ~~Act 4 as two floors~~ done: the seam (decision #54) and where
   they meet (#56).
5. ~~Endless mode and the run clock~~ done (decision #52). Not yet
   seen on a screen or played by a person.
6. ~~Per-act skies~~ done (decision #57); ~~the second sound voice~~
   done (#58). Not yet heard in an emulator or on hardware.
7. ~~A manual~~ done (decision #59): `MANUAL.md` and the booklet
   `manual/manual.html`, pictures by `make pictures`.

Floors 8 and 9 are the same two worlds with A and B exchanged, so their
reach figures match; the solver now also proves floor 9's "there and
back" (decision #50). Still noted: the solver warns that on both Alex
can stand at his home's height just off its box (harmless: AtHome
tests x).

## Current state (2026-08-13)

**Acts 1, 2 and 3 are complete.** Cold start → title on the dusk gradient →
the **waking-Marcus opening** → ten floors in order, each with narration.
The spatial ladder stands full height: wrap (always on) → portal →
world-swap, each verb kept as the next arrives (decision #18).

**Act 1 — wrap:**
1. **Together Again** — the boost carries over; the totem teaches per-colour
   homes. *"NOT EVERY CLIMB IS MADE ALONE."*
2. **The Low Door** — Marcus's gift: a tunnel only he fits. *"THE DOOR KNEW
   WHO IT WAS FOR."*
3. **The Wall** — the wrap twist: the answer is off the edge of the screen.
   *"THEY WENT THE OTHER WAY AROUND."*

**Act 2 — portal** (UP in a blinking 8px column teleports the active
character to that column's mouth):
4. **The Fold** — locked room: every home above a stack-proof shelf; the
   only move is the door. *"IT FOLDED."*
5. **The High Door** — old verb gates the new: guard walls around the
   column; Alex needs a boost to reach it, and the lintel is his home.
   *"TOO HIGH."*
6. **The Cross** — the doors cross the screen; portals stop meaning "up".
   *"SIDEWAYS."*

**Act 3 — world-swap** (UP while grounded in a thin 4px **rift** beam at
the screen's edge swaps which truth the room is in; you never move — the
world does; the sky's gradient reverses as the constant which-world tell):
7. **Two Truths** — the homes sit visible on their totem from frame one,
   provably unreachable in world A; world B owns the approach ladder (and
   its 16-du rungs gate Alex into a boost). *"TWO TRUTHS / ONE PLACE."*
8. **The Handoff** — world A's staircase ends at a shared perch in the
   beam; world B's continuation begins there. Proven: NEITHER world alone
   can finish (the perch sits 2 du above the best stack-jump), so the
   handoff is the only way. *"EACH TRUE / IN TURN."*
9. **The Way Home** — the twist: the stairs are in world B but the homes
   are in world A — swap there, climb, and the lamps VANISH (in B those
   ledges were never true), so swap back onto what you earned. *"THE WAY
   HOME / WAS THROUGH."*

**The world-swap grammar** (what makes three characters safe in a world
that rearranges itself — the workbench was Stella-only and never faced it):
swaps are **grounded-only** and **rift-gated**, and every box that differs
between worlds is **one-way** — no body can be left inside a new wall; the
worst a swap can do is drop you. The delivery is a **pointer swap** (world
B's interior planes + boxes live after the record; `SwapWorld` repoints
three pointers and reverses the sky), not the workbench's 24-byte-RAM bank
copy — RAM is full (the lamps own those bytes now), and the mapper chip was
never visible to the player anyway. See decisions.md #9's amendment.

**The solver** runs per-floor proofs on every `make`: solvable with help,
teaching load-bearing (wrap-off / portal-off / swap-off / each-world-alone
negative proofs), playability margins, and the art audits (portal and rift
columns: the ON/OFF plane copies must differ by exactly the column mask the
input tables claim). Adding a floor is one row in each floor table + a
record + a narration string + a proof row. `FLOORS=10,11` (env) limits
the proof to some floors while iterating; a full run takes about 3
minutes.

**The bank-1 annex.** The title and narration states never share a frame
with play, so both live in bank 1 now (frame loops, kernels, logic, all
text) — bank 0 hands over at `MainLoop`'s top and gets the frame back on
fire. That's what funded Act 3 (and what the F8 skeleton was keeping honest
for). ROM: exactly 8192 bytes; **bank 0 has 408 bytes free** (the README
previously said 11, which was stale by ~400 bytes and had been used to
justify "Act 4 will need a diet first" — it does not); bank 1 has ~2.5 KB
free.

Build & run: `make` → `build/stella-was-together.bin` (exactly 8192 bytes).
Note: Stella caches a ROM in memory — after a rebuild, quit and reopen the
`.bin` (a file change alone won't hot-reload).

## Version map — where everything lives

| What | Where |
|------|-------|
| **Real game** (title, Floor 1, narration, in-order flow) | current source, `src/main.asm` |
| **The workbench** (all mechanic prototypes: world-swap T1-T3, wrap W1, portal P1, wrap+portal WP1, the Meeting Place sandbox, + Floor 1 + the active→P0 colour fix) | git tag **`game2-workbench`** — `git checkout game2-workbench && make` to build & play it |
| **Design decisions** | [`../../docs/decisions.md`](../../docs/decisions.md) #9, #17-25 |
| **Design plan / act structure / discoverability rules** | [`DESIGN-KICKOFF.md`](DESIGN-KICKOFF.md) |

The prototype *floors* were removed from the real game (they were scaffolding);
the *capabilities* they proved live in the engine. See decision #24 for how
world-swap re-attaches in Act 3.

## What's built vs. planned

- [x] Engine: 3-character physics, sprite multiplexer, **active→P0** colour
      (the controlled character never flickers), always-on wrap, per-colour goals
- [x] Title screen (decision #28): the big STELLA mark lit in the neutral
      ramp, on the grey dusk gradient, TOGETHER set small beneath (no menu —
      decision #22). The Atari rainbow is saved for Game 4, when the world
      itself gains colour
- [x] **Greyscale world, colour = agency** (decision #27): the sky and
      platforms live on the neutral ramp, so every hue on screen belongs to
      something with a will — the characters and their home lamps. Sky ramps
      luma 0→8 (Game 1's void, grown a horizon); platforms sit at luma A, the
      one level no character uses, so nobody blends with the ground they
      stand on
- [x] State machine + in-order floor flow + between-floor narration (Game 1 text kernel)
- [x] **Marcus wake-up opening** (STATE_WAKE: the world assembles around
      Game 1's blue epilogue square; fire skips)
- [x] **Act 1 complete** — floors 1-3 (coop / Marcus's fit / the wrap twist),
      all solver-proven including the negative proofs
- [x] Solver upgrades: per-floor proof modes, helper-subset stepstools,
      wrap-off unsolvability gate; home heights **and boxes** are read from
      the ROM's `Floor?Home` tables, so the solver and the game cannot drift
      apart on where home is
- [x] Colour accessibility (decision #27): luma-ordered trio (Marcus <
      Stella < Alex in every state), HOME LAMPS (vacant homes blink — fast
      for the controlled character — and hold steady when their owner
      stands home), and Floor 1's shape echo (Alex's ledge is double-wide,
      like him)
- [x] **The completion beat** (`STATE_DONE`): the homecoming chord (#58; was Game 1's goal fanfare) and its
      90-frame hold, so a floor's closing image — all three standing home
      together, which is what decision #26 exists for — gets seen instead of
      cut straight to text. The dusk sky takes a gentle 2-luma breath (Game 1
      pulses its black background; Game 2 pulses what replaced it)
- [x] **`AtHome`: one definition of home**, shared by `CheckGoal` and the
      lamps, testing grounded + x/y box overlap — Game 1's rule exactly, which
      is what decision #26 means by one goal mechanic. Home used to be "CharY
      equals the home value", kept honest only by a per-floor solver audit —
      the guarantee lived in the level data, not the code. Acts 2-4 (portals,
      world-swap's two truths of one place, anti-gravity regions) make
      same-height surfaces the point rather than an accident, so the test
      moved into the ROM
- [x] **Act 2 (portal floors)** — the verb re-attached from
      `game2-workbench` (pointer-swap blink; feet-du mouths), three floors
      (locked room / boost-gated door / the doors cross), all proven:
      solvable, portal-off unsolvable, art-vs-table audit clean
- [x] **Act 3 (world-swap floors)** — grounded rift-gated swaps; the
      one-way-difference grammar (audited); F7/F8/F9 with swap-off and
      each-world-alone negative proofs; the sky reverses as the
      which-world tell. The bank-1 annex (title + story moved out of the
      game bank) funded it
- [x] **The floor clock** (decision #22 restored): left difficulty A arms
      a 45-second clock on every floor; at zero the floor starts over, as
      Game 1's story mode does. The signal is the world going dark, not
      red — #27 makes hue mean agency, so urgency is spent out of the
      sky's own luma instead, one step per four seconds over the last
      sixteen. Costs 77 bytes of bank 0 and 3 of RAM. Game 2 had no
      clock at all, which made the roomier cartridge strictly *more*
      forgiving than the 4K one
- [x] Act 4, floor 10 "The Seam" (wrap + portal + swap at one edge)
- [x] Act 4, floor 11 "Where They Meet"
- [x] Per-act sky palettes (altitude as the progress bar; decision #57)
- [x] Two-voice audio (decision #58): Game 1's lament, with a bass
      under it, home notes and a homecoming chord
- [ ] Dual-gravity variation floors where Act 4 wants them (decision #25)
