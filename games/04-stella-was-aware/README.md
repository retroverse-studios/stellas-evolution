# Stella Was Aware

**Game 4 of 4 · ARM coprocessor (Harmony/Melody cartridge, CDFJ)**

The finale. The door Flicker held open at the end of *Stella's Journey*
opens onto colour. The shapes of light at the edges of the 32K world are
legible now: the rooms of the earlier games, remembered. Stella
understands they are in a game, made as an homage. Alex refuses it, goes
on alone, and makes peace with it watching an echo move as he does. In
the space between frames they find Flicker, steady now: transformed, not
restored. And the ones nobody holds begin to move on their own, until in
the last room the player lets go and the four finish it themselves
([decision #99](../../docs/decisions.md)).

- **Theme:** meta-awareness and transcendence: "Their existence transcended their constraints, continuing in the minds of those who played their game."
- **Scope:** about twelve rooms in seven acts; four playable characters (#30), plus wordless echoes that are never touched
- **New:** full colour (every object and the background can change colour on every line); companions that repeat what you showed them, then choose for themselves, driven by the series' solver running on the ARM; a last room that plays itself
- **Kept:** the story, the world turned over, the endless game on its clock, the score, two players, SELECT's story restart, the choices with full settings
- **Tech:** C on the ARM for the game, 6502 assembly (DASM) for the kernel that feeds the TIA every line
- **Testing:** a Harmony cartridge (the final word), Stella 7 (emulates the ARM, not its timing), and perhaps the browser player (#99)
- **Homage stance:** spiritual homage, no borrowed characters; see [`docs/decisions.md`](../../docs/decisions.md) #6, including the upgrade path if Bithell Games grants a blessing

**Status:** prototyping. The story is in [`docs/creative-brief.md`](../../docs/creative-brief.md); what is settled, what is open and the prototypes in order are in [`DESIGN-KICKOFF.md`](DESIGN-KICKOFF.md). A proposal to put the seven acts on one spine, not yet decided, is in [`ACTS-PROPOSAL.md`](ACTS-PROPOSAL.md).

Where it stands (2026-12-13). Prototypes 0 and 1 are done; 2 was
measured and dropped (#108). In 3, Game 3's rules in C match its ROM
frame by frame (`tools/check_rules.py`: 220,238 frames of 577 cases),
and down is a direction around them (#110): each room has its own
walls, the frame can lie on the screen four ways, and a room can turn
over while it is played. **In a room that falls sideways the four turn
with it, and the sky stays at the top of the screen.** Prototype 3 plays
(#111): a room whose floor is a wall, the four turned and walking it by
the rules, under clouds that are smaller and slower the higher they
are. Split
gravity, where some fall against their room, is not done: it is a
change inside the rules. Letting go, the companions' minds, music,
words and packed rooms (prototypes 4 to 7) are not begun.

## Building

```
make            # build every prototype and run every check (about 10 minutes)
make proto0     # build one
```

Needs `dasm`, `arm-none-eabi-gcc`, `node` and `python3`, with `npm install` run once
in `site/player-src`. The first build fetches the CDFJ driver into
`build/` (decision #102); the repository holds only our own source.

| Path | What it is |
| --- | --- |
| `src/proto0.asm`, `src/arm/proto0.c` | Prototype 0: the pipeline |
| `src/proto1.asm`, `src/arm/proto1.c` | Prototype 1: four steady bodies under a sky that goes from day to night and back as you play (#105 to #107) |
| `src/arm/rules.c`, `src/arm/rules.h` | Game 3's rules of movement in C, matched to its ROM frame by frame; around them, down as a direction: each room's walls, the frame on the screen four ways, and the turn (#110) |
| `tools/rules_host.c`, `tools/check_rules.py` | The rules on the Mac beside Game 3's ROM, every frame; the gravity layer against the same mapping written out again in Python |
| `tools/mock_gravity.py` | The mock that decided #110, from prototype 1's own sprites: one room with down, down to the left, down to the right, and down to the left with the shapes kept |
| `src/proto3.asm`, `src/arm/proto3.c` | Prototype 3: a room whose floor is a wall, the four turned, playing by the rules (#111) |
| `src/kernel.asm`, `src/arm/kernel.h` | The event kernel: every line a list of writes timed to the cycle |
| `src/shell.asm` | The 6507's frame around the event kernel |
| `src/cal.asm`, `src/arm/cal.c` | The kernel's calibration ROM |
| `src/cdfj.h`, `src/arm/cdfj.h` | CDFJ's registers and streams, for the 6507 and for C |
| `src/arm/boot.S`, `src/arm/arm.ld` | The ARM code's entry and where it goes in the cartridge |
| `tools/build.sh` | Assemble, compile, assemble again; fails on ARM-mode library code |
| `tools/get_driver.sh` | Fetches the CDFJ driver and checks it byte for byte |
| `tools/run.mjs` | Runs a ROM in 6502.ts; fails unless every frame is 262 lines and the ARM runs clean; counts its instructions |
| `tools/calibrate.py` | Measures where timed writes land |
| `tools/check_proto3.py` | Prototype 3's checks: the turned four exact on both walls, the stick |
| `tools/check_proto1.py` | Prototype 1's checks: every character exact in shuffled frames, the ARM's time |

In Stella, prototype 3: open `build/proto3.bin`, F2 to start (Fn+F2 on
a Mac laptop). Up and down walk along the wall, space jumps away from
it, left or right with space takes the next character, F1 (SELECT)
moves the floor to the other wall, F5 (left difficulty A) runs the
clock 16 times as fast, F7 (right difficulty A) plays at random.

Prototype 1: open `build/proto1.bin`, F2 to start. Arrow keys move the
held character, space changes who is held, F1 skips to the next fade,
F5 runs the clock 16 times as fast, F7 shuffles everyone.

![A day in prototype 1, at 16 times the speed](art/proto1-day.png)

![One room, four ways down](art/gravity-mock.png)
