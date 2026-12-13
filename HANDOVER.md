# Handover notes

Written 2026-12-06, at commit `f47c0b6` on `main`. Main is the only
branch and the tree was clean. These notes are for whoever picks the
work up next, person or agent.

## Where the series stands

| Game | Cartridge | State |
| --- | --- | --- |
| 1. Stella Was Alone | 4K | Feature complete, with playtesters |
| 2. Stella Was Together | 8K F8 | Feature complete; rc3 is on the site |
| 3. Stella's Journey | 32K F4SC | Feature complete, with playtesters. Headroom's ceiling was fixed after testing began (#109); testers need the new build |
| 4. Stella Was Aware | 32K CDFJ (ARM) | Prototyping. This is where the work is |

`docs/decisions.md` is the authority for every decision, numbered.
Each game's `DESIGN-KICKOFF.md` (where there is one) and `README.md`
say what is settled and what is open.

## Game 4: what is done

All in `games/04-stella-was-aware/`. Read `DESIGN-KICKOFF.md` first,
then decisions #99 to #111.

- **Prototype 0, the pipeline** (#102). Our own boot code, headers and
  linker script. The CDFJ driver is fetched at build time and checked
  byte for byte; it is not ours, so it never goes in git.
- **Prototype 1, four steady bodies** (#105 to #107). An event kernel
  that writes TIA registers to the cycle lets four characters share
  lines without blinking. Banded sky with clouds and stars, and a
  day-and-night cycle on time played (three minutes), fading between.
- **Prototype 2, a wide room**: measured and dropped (#108). Rooms are
  mirrored and do not scroll.
- **Rules port** (#110). Game 3's rules in C (`src/arm/rules.c`),
  matched to Game 3's ROM on 220,238 frames. The rules never learn
  which way down points: gravity is a frame around them, mapped to the
  screen.
- **Prototype 3, a room whose floor is a wall** (#111). The four turn
  with gravity; the sky stays at the top. Parallax clouds and an easier
  swap were added after the first play (see the end of #111).

## Building and checking

From `games/04-stella-was-aware/`:

```
make            # build every ROM and run every check (about 10 minutes)
make proto3     # build one
python3 tools/check_proto3.py build/proto3.bin build/proto3.sym
```

Needs `dasm`, `arm-none-eabi-gcc`, `node` and `python3` (all on this
Mac), with `npm install` run once in `site/player-src`.
`tools/run.mjs` runs a ROM in 6502.ts headless; it fails unless every
frame is 262 lines and the ARM runs clean. Its options are read in
the file itself; there is no `--help`.

In Stella: open `build/proto3.bin`, F2 to start (Fn+F2 on a Mac
laptop). Up and down walk along the wall, Space jumps away from it,
left or right with Space takes the next character, F1 (SELECT) moves
the floor to the other wall, F5 runs the clock 16 times as fast, F7
plays at random.

## Traps that cost time

- **No division and no initialised variables in the ARM C.** The
  emulators run Thumb only, and libgcc's divide is ARM mode. Use
  `udiv()` from `src/arm/cdfj.h` or `div3`. `tools/build.sh` fails if a
  library helper or a `.data` section slips in.
- **Keep `-ffixed-r8 -ffixed-r9 -ffixed-r10 -ffixed-r11`** in the
  compile flags, or the emulator warns about LR.
- **Builds use `-Werror`.** Mixed signed and unsigned in a `?:` fails.
- **The event kernel's timing:** stores 8 cycles apart, never 9, within
  cycles 26 to 70. Calibration formulas are in decision #105 and
  checked by `tools/calibrate.py`.
- **ARM budget:** keep the busiest call under 75,000 instructions (the
  checks enforce it). Prototype 3 peaks near 66,000.
- **Shell edits on macOS:** `sed -i ''` gets mangled through the tools;
  edit files with a short Python script or an editor instead. The shell
  is zsh, which does not word-split variables.
- **The drive is exFAT**, so macOS litters `._` files. They are
  ignored; never commit them.

## Next steps

*Added 2026-12-13:* a later audit of the series proposed a different
order, with the repeat verb (prototype 4) before split gravity. Read
`games/04-stella-was-aware/ACTS-PROPOSAL.md` before starting on the
list below.

1. **Split gravity**: some of the four fall up and some down in one
   room. It is a change inside the rules, not just the frame.
2. **Three characters on the same lines** (a stack of three along a
   wall). The sprite-waiting path in prototype 3 has never run.
3. **Stella's orange** is hard to see against the low dusk-orange
   bands. Tune the band colours.
4. Prototypes 4 to 7: let go (a character repeats what you did), a mind
   (a companion finds its own route), music and words, packed rooms and
   memories of Games 1 to 3. See `DESIGN-KICKOFF.md`.
5. Test on a real Harmony cartridge.
6. Ask Bithell Games before production (#6).

The Game 4 README's "Where it stands" paragraph is dated 2026-12-03 and
does not mention prototype 3 being playable; update it next time.

## How the owner likes to work

- Commit and push only when asked. Commit straight to `main`. Commit
  messages end with `Co-Authored-By:` for the model that helped.
- Short replies: say where things stand first, then at most one
  question.
- Plain British English. No em dashes, no sales language.
- With any playable ROM, give the Stella keys (above).
- Explain a rule by saying what it is for.
- Do not commit third-party code without a licence (the CDFJ driver),
  secrets, or personal details.
- An ARM chip is used in Game 4 only. The other games and other
  projects stay without one.
- Do not touch the Deep Six project from here.
