# Stella's Evolution

> *Chase the beam.*

**Landing page:** https://stellasevolution.retroverse.studio ·
**Play in the browser:** [Stella Was Alone](https://stellasevolution.retroverse.studio/alone/),
[Stella Was Together](https://stellasevolution.retroverse.studio/together/) ·
**Download (RC3):** [Stella Was Alone](downloads/stella-was-alone-v1.0-rc3.bin),
[Stella Was Together](downloads/stella-was-together-v1.0-rc3.bin)

The site is hand-written HTML: `index.html`, a page for each released game
(`alone/`, `together/`) and their shared `site/site.css` and `site/play.js`.
The browser player in `site/player` is 6502.ts, built from `site/player-src`
with `npm install && npm run build`.

A four-part puzzle-platformer series for the **Atari 2600**, inspired by Mike Bithell's
*Thomas Was Alone*. Each game targets a real hardware tier of the 2600's lifespan,
from a bare 4K cartridge to a modern ARM-coprocessor cart, and the story's
complexity grows with the hardware. As the ROM expands, so does the characters'
awareness of their world.

"Stella" was the Atari 2600's internal codename during development. The name carries weight.

## The Series

| # | Title | Tech | Theme | Status |
|---|-------|------|-------|--------|
| 1 | **Stella Was Alone** | 4K, no bankswitching | Existence & isolation | Release candidate ([v1.0-rc3](downloads/stella-was-alone-v1.0-rc3.bin), [manual](games/01-stella-was-alone/MANUAL.md)) |
| 2 | **Stella Was Together** | 8K, F8 bankswitching | Connection & difference | Release candidate ([v1.0-rc3](downloads/stella-was-together-v1.0-rc3.bin), [manual](games/02-stella-was-together/MANUAL.md)) |
| 3 | **Stella's Journey** | 32K, F4 bankswitching, Superchip RAM | Purpose & complexity | Feature complete, with playtesters: ten stages and the epilogue, the story both ways up and the endless game, from [source](games/03-stellas-journey/) |
| 4 | **Stella Was Aware** | 32K CDFJ, an ARM coprocessor (Harmony/Melody-class) | Meta-awareness & transcendence | Prototyping, from [source](games/04-stella-was-aware/) |

Games ship one at a time, starting with *Stella Was Alone* (see `docs/decisions.md`).

## Repository Layout

```
docs/     Shared design documents for the whole series
games/    One folder per game (source, assets, build)
  01-stella-was-alone/
  02-stella-was-together/
  03-stellas-journey/
  04-stella-was-aware/
```

## Reading Order for the Design Docs

1. [`docs/creative-brief.md`](docs/creative-brief.md): story, characters, narrative arc
2. [`docs/design-document.md`](docs/design-document.md): gameplay, levels, scope, timeline
3. [`docs/gameplay-mechanics.md`](docs/gameplay-mechanics.md): addendum: "chase the beam" theme, bank-switching-as-puzzle mechanic
4. [`docs/technical-document.md`](docs/technical-document.md): RAM/ROM maps, kernels, physics, tooling
5. [`docs/atari-element-prioritization.md`](docs/atari-element-prioritization.md): what to cut when constraints bite
6. [`docs/decisions.md`](docs/decisions.md): the live decision log (start here to see what's settled)

## Toolchain

- **Assembler:** [DASM](https://dasm-assembler.github.io/) (6502 assembly)
- **Emulator:** [Stella](https://stella-emu.github.io/) for testing and debugging
- **Hardware validation:** periodic testing on a real Atari 2600 via flash cart
- **ARM game:** C (`arm-none-eabi-gcc`) on Harmony/Melody-class cartridge hardware, plus DASM for the 6507's side

## Who made this, and how

The story, the characters and the series are Michael Borck's. The code,
the level designs, the test tools and much of the documentation are
developed with the help of generative AI models (more than one, over
the life of the project), working under his direction. He plays every
build, reviews, edits and approves the rooms, the pictures and the
words, and decides what goes into the games. He does not review the
code line by line; the checks below do that job.
Later commits carry a `Co-Authored-By` trailer naming the model that
helped; earlier AI-assisted work is not marked commit by commit.
The account is [`AI-USE.md`](AI-USE.md); the longer statement is
[`HOW-THIS-WAS-MADE.md`](HOW-THIS-WAS-MADE.md).

The games are checked by programs written for this project, in Python,
on every build: a level checker that replays the engine's physics to
prove every room can be finished (`tools/check_levels.py`), a headless
6502 model of the console that plays every screen and times every
scanline (`tools/headless.py`), and the tool that draws the manual's
pictures from the ROM (`tools/manual_pictures.py`). None of them ships
in a cartridge. Why the project says all this is decision #43 in
[`docs/decisions.md`](docs/decisions.md); what "made the 4K way" means
is #42.

## On the Homage

This series is *inspired by*, not a clone of, *Thomas Was Alone*. All characters,
names, narration, and level designs are original. The final game acknowledges its
inspiration through wordless "echo" sequences with original, unnamed silhouettes
rather than borrowed characters (see `docs/decisions.md` #6). We gratefully credit
Mike Bithell's *Thomas Was Alone* as the spark for this project.

## License

- **Engine code** (under `games/`): [MIT](LICENSE): use it freely, including
  commercially, to build your own games.
- **Creative content**, meaning the design docs (`docs/`), story, characters, narration
  text, and level narratives, *including where embedded in source code or ROMs*:
  [CC BY-NC-SA 4.0](LICENSE-DOCS): share and remix with credit, non-commercially,
  under the same license.

In short: take the engine and make your own thing, even to sell; but Stella's
story and characters aren't for commercial reuse without permission.
