# Stella's Journey

**Game 3 of 4 · 32K ROM · F4 bankswitching with the Superchip (F4SC; 16K F6SC until decision #84)**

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

**Status (2026-12-13):** feature complete, with playtesters. Headroom's
ceiling was fixed after testing began (decision #109, below), so testers
need a build from this source. `build/journey.bin` plays from
title to score with the fourteen rooms and the epilogue (eleven stages), and has the
series' shape (decision #76):

- **The title** (decision #92) is the series' mark: the big STELLA in
  the grey ramp, JOURNEY small beneath it, and Stella standing under
  them, as Games 1 and 2 have it. Fire begins. SELECT steps through
  Game 2's four: one player, two (Alex stands beside Stella), the
  endless game (ember) with one, and with two. RESET keeps the choice.
- **The story:** the rooms in order, then the world turns over and they
  come again, then the closing screen: the run's time in seconds, the
  static falling around it, and a sliver of colour under it.
- **The endless game:** stages at random, either way up, on a clock.
  45 seconds, two fewer each stage, never fewer than the stage's own
  least. Under sixteen seconds the sky pulses ember. When the clock
  runs out: stages finished, and the time.
- **The story's clock** (decision #95): the left difficulty switch on
  A gives each stage a minute, read as the stage begins. The last
  sixteen seconds pulse ember, as the endless game's do, and at zero
  the stage starts over from its first room, without its words.
- **SELECT starts a story stage over** (decision #97), from its first
  room, as the clock running out does. The journey's time keeps
  counting. The endless game ignores it: no free tries there.

- **Two players** (decision #93): one joystick each, the first holding
  Stella and the second Alex. The view holds both. DOWN and fire takes
  the next character in view that neither holds, or lets go when there
  is none, so a climb only one shape can make never pins the pair.
- **The choices** (decision #90): push the joystick on the title. The
  game (1 PLAYER, 2 PLAYERS, ENDLESS 1, ENDLESS 2, or JUST READ), the sound (on, no music, or
  off) and the words (the narration on or off). JUST READ scrolls the
  whole narration up the screen, page after page, then the title.
  Above the rows: THE MENU HAS GROWN. SO HAS EVERYONE ELSE.

Keys in Stella: F2 is RESET, F1 is SELECT, and F5 and F6 put the left
difficulty switch at A (the story's clock) and B (with Fn on a Mac
laptop).
Push the joystick on the title for the choices. `make` builds it and
runs its 157 checks. The manual is [`MANUAL.md`](MANUAL.md), with a
booklet in [`manual/manual.html`](manual/manual.html) (decision
#94), and `make manual` draws its pictures from the cartridge. The
rooms are in [`ROOMS.md`](ROOMS.md); the design is in
[`DESIGN-KICKOFF.md`](DESIGN-KICKOFF.md).

### Known limits

What the game does less well than planned, and why. Each is told to
players too, in the manual's TWO PLAYERS and QUESTIONS AND ANSWERS.

- **Two players take turns** (decision #93). Each held character moves
  every other frame, two frames' worth at a time, so the motion is less
  smooth than one player's. Speed, jump height and landings are the
  same. The frame had no time for two walkers at once.
- **The view doesn't hold two players together** (#93). It follows the
  point halfway between them and does not stop them a screen apart, as
  the kickoff planned, so one can be off screen. The bytes ran out.
- **The story's clock is a minute for every stage** (#95), where the
  endless game gives each stage its own least. Bank 0 had 41 bytes
  free; a clock for each stage needed about 60.
- **A rider over a narrow solid** (#78): a stack's rider can pass a
  ledge's top while the stack's base falls past its side. No room
  lets it happen; a new room has to keep it so.
- **The static changes 15 times a second** (#63), at one brightness. It
  has not yet been watched by someone sensitive to flicker.

### Fixed since playtesting began

- **Headroom's ceiling was never solid** (decision #109, 2026-12-02).
  The rules read the list of solid boxes up to the first byte of 128 or
  more, and the ceiling is box 148 of its bank, so a stack of any height
  could pass through it and the room's puzzle could be skipped. The list
  is now read to its end marker, 255. Found by porting the rules to C
  for Game 4 and comparing the two frame by frame. Testers with an
  earlier build should take the new one.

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

## The game: the opening and room 1 (2026-11-29)

`src/journey.asm` is the game itself, on the prototypes' engine. See
decision #69.

- **The opening** holds on Game 2's last picture: the totem, with the
  three standing home on it. Then the totem's lamps go out, the room
  grows a ladder, and the view climbs to the new homes, the first
  scroll in the series. It comes back down and the stick is live.
  Fire skips it.
- **Room 1, "A Bigger World."** The totem is the bottom screen of a
  taller room. A ladder of small steps climbs through it to three new
  homes, stacked near the top.
- **A cast of three.** Flicker isn't met yet, and down and fire
  passes over it.
- **The finish,** as in Games 1 and 2. When everyone is home at once
  the lamps hold, the sky glows gold and fades, and the next room
  loads with the cast at its start.
- **The rooms** are planned in `ROOMS.md`: ten, easy first. All ten are
  built: "A Bigger World", "In the Way" (the three start in a row, and
  the first step bumps a friend), "Shoulders" (Alex and Stella can't
  get home alone), "The Stutter" (the static, met without Flicker),
  "Half Here" (Flicker waits over a strip of static and carries the
  others through it), "Headroom" (the stack has to fit under a ceiling), "Hold the Door"
  (two rooms joined by a gate), "The Edges" (the far switch is
  Flicker's), "The Question" (heads, a gate and the static) and "The
  Cost" (Flicker holds the last gate, and three walk out). Then the
  epilogue, "Three". After the last, room 1 comes round again.

Play `build/journey.bin` in Stella (`make run`). `make` builds it and
runs `tools/check_journey.py`: the opening, the cast, a route for
each room played in the cartridge, the finish, and a soak.

**The solver** (`tools/solve.py`) plays the cartridge's own rules,
without drawing, so it has no model of the physics to drift from the
game's. Heads, blocking, Flicker's stack and the static need no rule
of their own in it: whatever the game does, it does.

| Command | What it does |
| --- | --- |
| `make routes` | Finds a way to finish every room and keeps the routes in `tools/routes.json`. Seconds for a simple room, about a minute and a half for room 3 |
| `make` | Replays every route in the whole cartridge. That replay is the proof a room can be finished |
| `make deadends` | Looks for the obvious dead ends: places one character can get to alone that nobody can get it back from. Minutes a room |
| `make lessons` | Tries each room without what it says it needs (Flicker, so far): the others must not be able to get home. A few minutes |
| `make film ROOM=3` | Saves a room's route as `build/room3.gif`, to watch |
| `make checksolver` | Builds a test cartridge with a pit nobody can climb out of, and checks the solver reports it |

**The world turned over** (decision #74): set the console's colour
switch to B&W (F4 in Stella; F3 is colour) and the picture turns
upside down. The rules don't change, so every room is finished the
same way. For now the switch does it, until the game has an ending to.

**The sound** (decision #89): "the journey", Game 1's lament that
climbs on where it used to stop, over Game 2's bass. A note for each
home reached, the homecoming when a room is finished (with a rest
where Flicker's note was, when it stays behind), and sounds for jumps,
landings, the static and the gates.

**The narration** (decision #88): pages of small white text on black
after the title's fire, before most stages and after the epilogue,
rows appearing one at a time. Fire shows the rest, then turns the
page. `make story` prints the words, which are drafts.

**The banks** (decisions #72, #84, #85, #88): bank 0 runs the frame.
Banks 1 and 4 hold the rules, the same code in each with half the
rooms' boxes, so the rules run in the bank their room is in. Banks 2
and 3 do the same for the drawing: each holds the drawing loop and
five rooms' pictures. Banks 5 to 7 hold the narration, the same code
in each, banks 5 and 6 as full of pages as they go; bank 7 also holds the sound and the
choices and the closing screen, which calls on bank 0 for its number
(DigitTramp, PlaceTramp). Bank 1 alone draws the title and runs its
input (TitleFrame, TitleInput), since the title's room is always bank
1's; bank 4 alone has the gates (GateCheck, ChangeRoom), since every
room with a gate is bank 4's (decision #93).

**The sky** (decision #91): Game 2's dawn, faltering. The opening has
Game 2's last sky, band for band; the light holds for three stages,
then pulls back towards the horizon stage by stage, until the last is
nearly black. Each version of a drawing block has its own sky now.

**The closing screen** (decision #91): the run's time, as Games 1 and
2 end, and what comes next. The static the cast has dodged all game
falls around the number, every speck the same way, a line at the
static's own rate: disorder become weather, which Game 4 opens on.
Under the number is a sliver of turquoise, brighter at the bottom like
a horizon: the first colour that belongs to nobody (#27), and the
tease for Game 4, as Game 1 ended on Marcus's blue square and Game 2
on Flicker's dot. The endless game's score stays plain ember.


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
| `src/journey.asm` | The game |
| `src/world.inc`, `src/worldp.inc`, `src/worldp4.inc`, `src/world2.inc`, `src/world3.inc` | Its rooms, made by `tools/genroom.py`: what bank 0 reads, each rules bank's tables, and each drawing bank's pictures |
| `tools/check_journey.py` | The game's checks, and each room's route played in the cartridge |
| `tools/solve.py`, `tools/routes.json` | The solver, and the route it found for each room |
| `tools/check_solver.py` | The solver's own check, against a room with a dead end |
| `MANUAL.md`, `manual/manual.html`, `tools/manual_pictures.py` | The manual, its printable booklet, and the tool that draws its pictures from the cartridge (`make manual`) |
