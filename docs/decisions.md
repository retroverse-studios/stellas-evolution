# Stella's Evolution: Decision Log

> Decisions that need to be made before or during development.
> Mark each as DECIDED with the outcome and date when resolved.

---

## 1. Target Platform for Development

**Question:** Develop directly in 6502 assembly for real Atari 2600 hardware from the start, or prototype in another language first?

**Options:**
- A) **6502 assembly from day one** — authentic, no throwaway work, but slow iteration
- B) **Prototype in Python/web, then port** — faster iteration but porting is significant work and doesn't map 1:1 to hardware constraints
- C) **Assembly with Stella emulator** — real assembly but test in emulator, hardware validation later

**Considerations:**
- The original technical document is written entirely for real hardware (RAM maps, ROM layouts, cycle budgets)
- The bank-switching-as-puzzle-mechanic only works authentically in real assembly
- Prototyping in another language won't teach you about TIA timing constraints
- The homebrew Atari community (AtariAge) can help with assembly questions

**Recommendation:** Option C. Write in assembly, test in Stella emulator, validate on hardware periodically.

**Status:** DECIDED (2026-07-04) — Option C. 6502 assembly with DASM, tested in the Stella emulator, validated on real hardware periodically.

---

## 2. Narration Style

**Question:** How is the story presented to the player?

**Options:**
- A) **Text screens between levels** (Thomas Was Alone style) — the creative brief assumes this
- B) **Environmental storytelling only** — no text, level design tells the story
- C) **Hybrid** — minimal text in 4K, increasing narration through the series
- D) **External narration** — story told in a companion booklet/website (classic Atari approach)

**Considerations:**
- Text on the 2600 is expensive (eats ROM)
- The creative brief has specific dialogue written for each game
- The 4K version has almost no room for text
- Classic Atari games shipped with detailed manuals that told the story

**Status:** DECIDED (2026-07-04) — Option C (hybrid). The 4K game's five key narrative moments in the creative brief are its entire text budget (3-5 screens); narration grows with each installment. Option D (a story manual) can complement a physical release (see #7) but is not the primary vehicle.

---

## 3. Number of Characters per Game

**Question:** Stick with the original 2-2-3-5+ character progression, or adjust?

**Original plan (design-document.md):**
- "Stella Was Alone" (4K): 2 characters (Stella + Alex)
- "Stella Was Together" (8K): 3 characters (+ Marcus)
- "Stella's Journey" (16K): 3 characters with enhanced abilities
- "Stella Was Aware" (ARM): 5+ characters including original "echo" characters

**Alternative (from gameplay-mechanics addendum):**
- Consider a 4th character "Flicker" in the 16K version (circle, flickers between banks)
- Or introduce Flicker in the ARM version as an echo element

**Considerations:**
- Each character on the 2600 requires sprite multiplexing — more characters = more complex kernel
- 3 characters in 8K is already ambitious for sprite multiplexing
- The Flicker concept is clever but adds significant technical complexity
- Mitigating factor: Flicker is *drawn* every other frame by design, which is exactly what 2600 sprite multiplexing produces anyway — the "limitation" is the character

**Status:** DECIDED (2026-07-04) — Progression is now 2-3-4-5+. Flicker joins mid-game in "Stella's Journey" (16K) as the emotional core of that game's story (see creative-brief.md and #11). Flicker is playable if the 16K kernel budget allows a fourth multiplexed sprite; the fallback is a scripted companion that follows the active character — the narrative works either way. Validate kernel cost early in 16K prototyping.

---

## 4. Scope for First Release

**Question:** Ship all 4 games, or release incrementally?

**Options:**
- A) **All 4 at once** — complete experience but years of development
- B) **One at a time** — "Stella Was Alone" first, gauge interest, then continue
- C) **First two together** — 4K + 8K as a natural pair, then 16K + ARM later

**Considerations:**
- Option B lets you validate the concept with the smallest investment
- The 4K game alone is a complete experience (the creative brief confirms this)
- Physical cartridge production is easier for individual releases
- The narrative works both as standalone (4K) and as a series

**Recommendation:** Option B. Ship "Stella Was Alone" first. It's the purest expression of the concept.

**Status:** DECIDED (2026-07-04) — Option A, per the author: develop the games sequentially but hold the official release so all four ship together as an anthology (the "evolution boxed set"). Mitigation for the long feedback gap: share each finished game's ROM with the AtariAge homebrew community as a beta — playtesting and buzz build across the years while the boxed set stays the event.

---

## 5. Connection to SwipeVerse / RetroVerse Brand

**Question:** Is Stella's Evolution connected to the other RetroVerse games?

**Options:**
- A) **Completely separate** — standalone Atari game
- B) **Easter eggs** — subtle RetroVerse references hidden in levels
- C) **Shared universe** — Stella exists in the same multiverse as SwipeVerse
- D) **Cross-promotion** — reference each other in marketing but not in-game

**Considerations:**
- Stella's Evolution targets actual Atari hardware; SwipeVerse is a web game
- The audiences may not overlap much
- Easter eggs are low-cost and fun (e.g., a RetroVerse logo hidden in a level)

**Status:** OPEN

---

## 6. The Thomas Was Alone Homage (ARM Game)

**Question:** How literal is the crossover with Thomas Was Alone?

**Options:**
- A) **Direct crossover** — Thomas and friends appear as named characters (needs Mike Bithell's blessing)
- B) **Spiritual crossover** — shapes that are clearly inspired by but not named Thomas
- C) **Meta-reference** — the characters discover they're an homage, but don't literally meet Thomas

**Considerations:**
- Option A requires IP permission from Mike Bithell / Bithell Games
- Option C is the safest and most interesting narratively
- Game mechanics are not copyrightable; character names, narration text, and titles are the protected expression
- The intent is to do right by the original, not merely to stay legal — permission will be sought regardless

**Status:** DECIDED (2026-07-04) — Option C is the baseline. The ARM game was retitled from "Stella Meets Thomas" to "Stella Was Aware", and the crossover was rewritten as wordless "echo" sequences with original, unnamed silhouettes (see creative-brief.md). Crediting the inspiration by name ("an homage to Mike Bithell's Thomas Was Alone") in the credits/README is fine and honest.

**Upgrade path:** Contact Bithell Games before the ARM game enters production. If they grant a blessing, the echoes can be upgraded to a literal named cameo (Option A) as a bonus — the design works either way. If they decline or don't respond, ship Option C unchanged; nothing depends on the answer.

---

## 7. Physical Cartridge Production

**Question:** Produce physical Atari 2600 cartridges?

**Options:**
- A) **ROM-only** — distribute as .bin files for emulators and flash carts
- B) **Limited physical run** — small batch through AtariAge or similar
- C) **Full production** — professional packaging, manual, box art

**Considerations:**
- Physical carts are meaningful for the retro community
- AtariAge offers homebrew cartridge production services
- Costs vary: ~$30-50 per cart for small runs
- The story content could go in a physical manual (classic Atari style)

**Status:** OPEN

---

## 8. Development Tools

**Question:** Which assembler and toolchain?

**Options:**
- A) **DASM** — the standard for Atari 2600 homebrew (used in technical-document.md)
- B) **ca65 (cc65 suite)** — more features, used by some modern homebrew devs
- C) **Batari Basic** — higher-level language that compiles to 2600 (limits control)

**Considerations:**
- DASM has the most 2600 community support and examples
- The technical document already specifies DASM
- Batari Basic would speed development but limit the TIA-level control needed for the puzzle mechanics

**Recommendation:** DASM, as specified in the technical document.

**Status:** DECIDED (2026-07-04) — Option A, DASM. Revisit only if a concrete blocker emerges.

---

## 9. Bank-Switching as a Puzzle Mechanic

**Question:** Adopt the gameplay-mechanics addendum's proposal to make bank switching a core puzzle mechanic (parallel world states per ROM bank) in the 8K and 16K games, or keep bank switching as a purely technical detail?

**Options:**
- A) **Adopt fully** — parallel world states are the signature mechanic of games 2 and 3
- B) **Adopt partially** — a few showcase levels use it; most levels are conventional platforming
- C) **Reject** — keep the original design's conventional cooperative puzzles

**Considerations:**
- This is the single biggest open design question: it reshapes level design, ROM budget, and possibly the character-switching scheme for games 2 and 3
- It is the strongest idea in the addendum — the mechanic maps 1:1 to real hardware and teaches the player something true
- It adds real technical risk: level state must survive bank switches within 128 bytes of RAM
- It does not affect the 4K game, so development can start before this is decided

**Recommendation:** Design 3 bank-switching puzzles on paper (per the addendum's next steps) before committing. Decide after the 4K game ships.

**Status:** DECIDED (2026-07-15) — **Option B (showcase levels), not the spine.** The
paper puzzles were built and solver-proven in ROM (floors T1/T2/T3 of the Game 2
prototype: locked-room, wall-here/path-there, forced mid-air switch — each proven
unsolvable without the toggle). The mechanic *works* and is tractable. But playtesting
showed the full-screen world-swap reads as "teleport to a different place," not "same
place rearranged" — cognitively heavy for 8K. It becomes the hardest *final* rung of
Game 2's spatial ladder (see #18), not the mechanic throughout. Its "two truths of one
place" idea may migrate to Game 4's meta-awareness theme. The lighter spatial verbs that
carry Game 2 — screen wrap and in-screen portals — need no bank switching at all, so 8K's
spare banks free up for characters, levels, and animation.

**AMENDMENT (2026-08-13) — how Act 3's swap is actually delivered, and the
grammar that makes it safe.** Two things the prototype never had to face:

- **Delivery: pointer swap, not bank switch.** The workbench moved world B's
  planes through a 24-byte RAM copy (`PFRam`); the real game's RAM is full
  (the home lamps own the old per-state-union bytes). So a dual floor's
  record carries world B's interior planes and boxes after the world-A
  record, and the swap repoints `PF1Ptr/PF2Ptr/PlatPtr` and reverses the sky
  gradient — the which-world tell runs on the luma channel (ramp backwards),
  not a warm/cool hue flip, per #27. The mapper chip never switches during
  play at all. What the player learns — "this place has two truths" — is
  unchanged; the hardware poetry was never visible to them. (Bank 1 did not
  go to waste: it is the ANNEX — title and narration live there, which is
  what paid for Act 3's bank-0 bytes.)
- **The grammar: only ONE-WAY boxes may differ between worlds, and swaps are
  grounded-only and rift-gated.** The workbench was Stella-only; with three
  characters, swapping a solid wall in leaves any friend standing in its
  footprint embedded in it — a silent rules-violation the series' teaching
  style can't announce. One-way ledges never side-block, so the worst a swap
  can do is drop you (legal). The rift gate makes every swap moment a finite
  standing state the solver can prove clear in both worlds. The workbench's
  mid-air switch (T3) is retired by the grounded rule — the solver only
  models standing states, and an unprovable verb is a bug farm.
  `check_levels.py` audits both rules on every build, plus the rift art
  mask, plus the negative proofs (no-swap, and for the interleave floors,
  each-world-alone).

Also settled by Act 3's floors: homes are fixed across worlds (the truths
differ in what you can STAND on, never in where home is), and place-and-hold
(#26) therefore forces every floor's homes to coexist in ONE world — the
"her truth / his truth" split ending is impossible by construction.

---

## 10. Repository Structure

**Question:** One repository per game, or a single monorepo?

**Options:**
- A) **Monorepo** — one repo, `docs/` for shared design docs, one subfolder per game under `games/`
- B) **Repo per game** — four repos plus a fifth for shared docs

**Considerations:**
- The design docs cover all four games and are shared by all of them
- Each game's engine builds on the previous one — code carries forward
- A solo project benefits from a single history and issue tracker
- If a game later needs its own repo (e.g., for a separate release community), `git subtree split` can extract a subfolder with history intact

**Status:** DECIDED (2026-07-04) — Option A. Monorepo with `docs/` and `games/01-stella-was-alone/` through `games/04-stella-was-aware/`.

---

## 11. Loss and Sacrifice in the Story Arc

**Question:** Does the series include real loss, or is the arc uninterrupted growth and harmony?

**Options:**
- A) **Real loss** — a character is sacrificed and the loss is permanent within that game
- B) **Fake-out loss** — a character appears lost but returns within the same game
- C) **No loss** — the arc stays purely about growth and connection

**Considerations:**
- Without stakes, the ARM game's transcendence is handed to the characters rather than earned
- "Thomas Was Alone" drew much of its power from melancholy and sacrifice
- Flicker is the natural candidate: a character who was always only half-there
- A children-friendly tone is preserved if the loss is quiet, chosen, and ultimately answered

**Status:** DECIDED (2026-07-04) — Option A, with a consolation: Flicker sacrifices itself at the end of "Stella's Journey" (16K) to hold the way open, and the loss stands for the whole of that game's ending. In "Stella Was Aware" (ARM), Flicker is found persisting in the space between frames, among the echoes — transformed, not restored. The theme: what is loved persists, but not unchanged. Revisit tone during playtesting if it lands too heavy.

---

## 12. 4K Level Count and Narration Placement

**Question:** How many levels in "Stella Was Alone", and does the narration live in ROM, the manual, or both?

**Considerations:**
- ~2.0KB of the 4KB ROM is free at v0.3 (7 levels)
- A level costs 73 bytes; the 48px text kernel + font + the five script lines costs ~650-850 bytes — both fit together
- Classic Atari games told the story in the manual; decision #2 chose hybrid narration
- The five creative-brief moments are one-liners — cheap in ROM, and they're the emotional skeleton

**Recommendation:** 10 levels + the five short in-ROM text screens (both fit), with the expanded prose version of the story in the manual for the physical release. Levels win any remaining space fight.

**Status:** DECIDED (2026-07-29, recorded retroactively — shipped since v0.4) — the
recommendation, in full and unchanged. `NUM_LEVELS = 10`, and the creative brief's five
moments are the entire in-ROM script (`tools/gentext.py` SCREENS): "STELLA WAS ALONE." /
"THERE HAD TO BE MORE" / "AND THEN THERE WERE TWO." / "TOGETHER, THOUGH..." before levels
1, 2, 3 and 6, and "THE WORLD SHIFTED. CHANGED." at the ending. `LvlStory` maps levels to
screens; `$FF` means "no narration, straight into play". Both fit with ~110 bytes to
spare. The expanded prose lives in `MANUAL.md` for the physical release, per #2's hybrid.

---

## 13. Replayability Variations (4K)

**Question:** Random/procedural levels, alternate goal placements, timed modes — how much replayability, and by what mechanism?

**Considerations:**
- Author preference: strong fixed storyline with small tweaks, not roguelike randomness
- Runtime procedural generation can't be solvability-checked in 4K — an unsolvable level is a shipped bug
- Pre-validated variety is safe: 2-3 authored goal positions per level, one picked at level start (costs ~2 bytes per extra spot + ~20 bytes of code)
- Timed mode is the classic 2600 variation; the console difficulty switches are free UI (no menu needed). Per-level timer beats a global one (a global timer compounds early mistakes)
- Timer display can be ambient: background color creeps toward red as time runs out — tension without a score kernel

**Recommendation:** Fixed levels and story. Replayability = (a) alternate pre-validated goal spots chosen at random per playthrough, (b) Difficulty A switch = per-level timer with color-creep. No runtime procgen in the 4K game; revisit a generated "bonus room" mode for the 8K game.

**Status:** DECIDED (2026-07-04) — implemented as: alternate goal spots; timed mode (SELECT on title or difficulty A); a run clock with the total shown on the epilogue; and **Quest 2** — after the ending, fire replays all ten levels with the *view* rendered upside-down (physics/controls unchanged, timer forced). Note: rotating level *geometry* was investigated and rejected — flipping geometry breaks jump-chain solvability, and 90°/270° can't be represented by the playfield hardware. Runtime procgen rejected for 4K; revisit for the 8K game.

---

## 14. Level Solvability Tooling

**Question:** Should an external tool verify that levels (and any physics/goal variations) are actually completable?

**Considerations:**
- Levels are pure data (73-byte records) and jump arcs are closed-form — a small Python solver can build the reachability graph per character, including head-boost edges
- Every new variation axis (alternate goals, timers, tweaked physics) multiplies the combinations a human must hand-verify
- The same solver enables the generate-offline / validate / hand-curate / bake-as-data pipeline if generated levels are ever wanted — generation happens on a modern machine, never in ROM

**Recommendation:** Build `tools/check-levels.py`, run it from `make` so an unsolvable level breaks the build. Author levels by hand; use the solver as the safety net (and later, optionally, as the filter for generated candidates worth hand-curating).

**Status:** DECIDED (2026-07-29, recorded retroactively — shipped since v0.4) — the
recommendation, and it has more than paid for itself. `tools/check_levels.py` exists in
**both** games, re-implements the ROM's exact physics tables, and runs from `make` as its
own always-run target (not a step inside the ROM recipe — that shape silently skipped the
proof whenever the ROM happened to be up to date; fixed in both Makefiles 2026-07-29).
Levels are authored by hand; the solver is the net. Real bugs it caught, none of which a
human had noticed:
- Alex could not jump onto Stella's head (she is 9 du tall, his jump rose 8.2) — G1 v0.4.
- A solo-cheat on G1 levels 7 and 9: perch goals were tappable mid-air, so the boost
  levels could be beaten without the boost (#17, RC2).
- Marcus's Floor 1 regression when his jump grew to 16 du for Floor 2's sill: his overshoot
  landed exactly on the old 60 ledge and his own home became unreachable (G2, Act 1).
It has since grown negative proofs too — G2 Floor 3 is asserted UNSOLVABLE with wrap off,
so a floor's *teaching* is proven load-bearing, not just its solution proven to exist.
Generated levels remain unbuilt and unneeded; the generate/validate/curate pipeline stays
available if a "bonus room" mode is ever wanted (#13).

---

## 15. Next-Game Teaser in the 4K Ending

**Question:** Should the 4K game end with a glimpse of what's coming in "Stella Was Together"?

**Options:**
- A) **Marcus cameo** — an inert blue square visible in the final level or on the win screen; he's the 8K game's headline
- B) **Strange-physics room** — one low-gravity level as a 16K foreshadow
- C) **Text only** — closing line hints at expansion ("The world shifted. Expanded.")

**Considerations:**
- The ball sprite is free; showing it blue needs a scanline color trick (kernel budget) or can simply appear on the win screen where budget is loose
- Option A matches the story: the 8K game opens with Marcus's arrival
- The creative brief's closing line already implies expansion — text costs nothing once the text kernel exists

**Recommendation:** A + C: closing narration line, and a small blue square quietly present on the win screen (upgrade to an in-level cameo if kernel budget allows).

**Status:** DECIDED (2026-07-29, recorded retroactively — shipped since v0.4) — **A + C, and
it turned out to be load-bearing.** The closing screen carries "THE WORLD SHIFTED.
CHANGED." (screen 4), and `EnterWin` puts a small blue square below the run time — missile
1, 8px, breathing on a slow four-shade cycle (`SqCol`), unexplained and unnamed. The
in-level cameo was not needed and would have cost kernel budget for less mystery.

Not merely a teaser in hindsight: that square **is** Marcus, and Game 2's opening
(`STATE_WAKE`) is a deliberate recreation of this exact screen — black void, the small blue
square, alone — which the new world then assembles itself around, his eyes appearing as the
moment he wakes (see #21 and #23). The two games are joined at this image. Neither the
epilogue square nor the wake-up opening may be changed without the other.

---

## 16. Background Audio in the 4K Game

**Question:** Is background music worth the bytes, or is that the 8K game's territory?

**Considerations:**
- Channel 1 is unused (all effects run on channel 0)
- The gameplay-mechanics addendum already specifies the 4K approach: a single sustained drone (AUDC 1) whose pitch rises with progress — ~20-30 bytes total
- Real melodies fight TIA's detuned scale and eat ROM; the addendum assigns two-voice harmony to the 8K game

**Recommendation:** Implement the addendum's drone: low hum that rises in pitch each level — "the world waking up." Defer anything melodic to the 8K game.

**Status:** DECIDED (2026-07-29, recorded retroactively — shipped since v0.6) — the drone,
and it grew slightly past the recommendation because the bytes were there. `PlayExtras`
runs channel 1 (AUDC1 = 1) as a **four-note rising figure** (`ArpOff` = 8,5,3,0) over a base
pitch of `23 - 2*Level` — so the figure transposes up every level, and the world audibly
wakes across the run rather than only humming higher. Under time pressure (`TimerSec` < 16)
the figure doubles its tempo, which is the timed mode's tension carried in sound rather than
in a score display, matching #13's ambient-feedback principle. Effects stay on channel 0
(jump / land / goal fanfare) — the two channels never fight.

Still true: nothing melodic in the 4K game, and two-voice harmony remains the 8K game's
territory. **Game 2 currently has no background audio at all** — its two-voice score is
outstanding work, tracked in that game's README.

**AMENDMENT (2026-11-25) — a tune in the 4K game after all, on one voice.** The author
overturned "nothing melodic in the 4K game" when the two options were put side by side:
a one-channel tune in Game 1 costs Game 2 nothing that two voices do not still dwarf
(one voice becomes two; a hum becomes harmony), whereas the other candidate for Game 1's
first impression — the rainbow mark — would have spent something that belongs to Game 4.
What survives of the original decision: **one voice only** (channel 0 stays the
effects), and nothing that needs a second channel to be heard.

Three drafts were rendered as WAV previews and the author chose **the lament — at
the quicker of the two speeds it was heard at**, having been drafted at half that.
(`src/tune.inc`: TEMPO 4, STRIKE 2.) The two losing drafts and the old drone,
kept for A/B until the choice was made, were deleted afterwards; they are in the
history of commit `c3aa78a`. The tune has not been heard in Stella or on hardware
yet. Three things were learned building it and are now rules:

- **A pure TIA tone cannot transpose in tune.** The drone's "a little higher each
  level" is gone; it cannot be done with a melody, so the tune is the same on every
  level and the *tempo* carries the urgency instead.
- **A 32-step table cannot be indexed from the 8-bit frame counter.** Shifted right
  five times it only counts to seven, which was all the four-note figure needed. The
  tune has its own step counter (`TuneStep`, one byte).
- **`HURRY` is a decision, not a given.** With the tune already quick, doubling it
  again under pressure is a choice the author may want to hear before it ships; one
  constant in `tune.inc` turns it off.

## 17. Collision Model — Boxes Span Exactly What They Draw (4K, RC2/RC2.1)

**Question:** RC1 let Stella slide *through* the sides of platforms that were drawn as solid blocks — the collision boxes only blocked landings from above, not sideways movement. Fix it, leave it (lore: "the programmers got better across the series"), or make honest collision a Game 2 feature?

**Options:**
- A) **Leave RC1 as-is** — Stella's slide-through is a quirk; save the fix for Game 2
- B) **Fix in Game 1 now** — every drawn-solid platform truly blocks
- C) **Keep some one-way shelves** as a deliberate, thin-drawn mechanic

**Considerations:**
- Nothing has shipped publicly as final (decision #4 holds the boxed set); RC is a freeze label, not a release
- The manual's signature promise is "every level is mathematically verified to be completable" — thin if the solver doesn't model side-blocking
- Stella sliding under a barrier was silently *borrowing Alex's whole identity* ("he could slip beneath barriers that stopped her cold") — the bug erased his uniqueness
- The audit found all 18 "shelves" were drawn as full slabs; there were no genuine thin shelves to preserve

**Status:** DECIDED (2026-07-15) — **Option B, in two passes.** RC2: all 18 shelves made
truly solid; the solver taught side-blocking, one-way semantics, and boost runs, and it
caught a real solo-cheat on levels 7/9 (goal markers were tappable mid-jump). RC2.1: the
one carried-over exception (the "bottom-79 rule," which shaved a ledge's underside by 1 du
so Stella could still squeeze under) was removed after playtest — it read as clipping.
Now **every collision box spans exactly its drawn extent, in both orientations**; the
global scan finds zero body/slab overlaps. Levels 6 and 10 were minimally redesigned
where an under-ledge route was lost. RC2.1 is the public beta. One-way shelves remain an
*unspent* idea for Game 2. See `games/01-stella-was-alone/RC2-NOTES.md`.

---

## 18. Series Spatial-Scale Progression, and Game 2's Spatial Ladder

**Question:** Beyond hardware tier and character count, is there a third axis the series can grow along — and what is Game 2's core spatial mechanic?

**Considerations:**
- The series' founding image is Stella's world *expanding as the ROM expands* ("four kilobytes of existence… there had to be more")
- Game 2's world-swap (see #9) proved UX-heavy; playtesting pointed toward lighter, more legible spatial verbs
- Each game should introduce its spatial idea *fresh* — the value of a mechanic depends on its absence in the prior game

**Status:** DECIDED (2026-07-15) — a third progression axis: **perceived spatial scale grows
with the ROM.**
- **Game 1 (4K):** bounded, one static screen; the world can *flip* (upright → inverted,
  the Quest-2 second half) but never grows. Confinement is the point — it stays sealed, no
  backport of later spatial tricks.
- **Game 2 (8K):** still one screen, but its *space connects* — topology, not size. Its
  own internal ladder, in rising difficulty and conceptual weight:
  **wrap → portals → world-swap** (move through space → shortcut through space → change
  space itself). Wrap and portals are single-world and need no bank switch; world-swap
  (#9) is the hard final rung. **Wrap is the always-on baseline (decided 2026-07-15):**
  the screen edges connect on *every* floor — the world is a cylinder — and portals and
  world-swap layer on top of that ever-present wrap. Verbs accrete; they are not swapped
  in and out. (The prototype's isolated wrap/portal/world-swap floors were for testing
  each verb cleanly; the shipped game turns wrap on everywhere.) A hard boundary, where a
  puzzle needs one, is a wall placed just inside the edge — the world still wraps, that
  spot is blocked.
- **Game 3 (16K):** the world *extends* — scrolling, connected rooms, a journey ("Stella's
  Journey"). This is where breadth, not just depth, arrives. *Amended 2026-11-28 by #65:
  rooms are tall and scroll up and down only. They join sideways through gates, and
  nothing scrolls sideways.*
- **Game 4 (ARM):** transcendent — the screen becomes a window onto something larger.

All three prototype verbs are built and solver-proven load-bearing (wrap floor W1, portal
floor P1, world-swap floors T1–T3). See `games/02-stella-was-together/DESIGN-KICKOFF.md`.

---

## 19. Three-Character Sprite Multiplexing (8K Kernel)

**Question:** The 2600 has two player sprites; Game 2 has three characters (Stella, Alex,
Marcus). How are three drawn on two sprites?

**Options:**
- A) **Full sort/multiplex** every character across both sprites each frame
- B) **P0 dedicated, P1 time-shared** — one character owns P0; the other two share P1
- C) **Flicker all three** at 30 Hz always

**Considerations:**
- A stable 262-line NTSC frame matters more than cleverness; the kernel is cycle-tight
- The gameplay-mechanics addendum embraces flicker-as-multiplexing rather than hiding it — level design rewards vertical separation
- Flicker foreshadows Game 3's Flicker character (the artifact made canonical)

**AMENDMENT (2026-07-29) — pair whoever SEPARATES, not whoever is inactive.**
P1 can carry two characters solid, because it hops mid-frame. So the question was never
"which two are inactive" but "which two separate": pair those on P1 and give the odd one
out P0 to itself, and nothing flickers. Only when NO pair separates — all three at one
height, which on a flat floor is every pair — is flicker forced, and then P0 goes to the
active character exactly as this decision always said. Pairs are tried preferring the one
NOT containing the active character, so the character you control keeps P0 to itself
whenever possible (a hop tenant is solid and would not flicker either, but it can clip a
du at the hop, and the one you are steering should never wear that). No kernel change —
the hop machinery, the cycle-counted repo lines and the boundary guards are untouched;
only the choice of who sits in which slot, made in vblank.

The other half is level design, which this decision already anticipated ("level design
rewards vertical separation") but which Floor 1 was violating: three characters standing
on one floor have their feet at the same du, so every pair overlapped and the worst case
was permanent, on the first floor of the game. Marcus now wakes PERCHED on the totem's
first step. Together the two changes took Floor 1 from flicker in all three states to
flicker in none.

**Status:** DECIDED (2026-07-15) — **Option B.** Stella owns P0; Alex and Marcus time-share
P1. When their scanlines don't overlap, the kernel repositions P1 mid-frame (an inline
RESP1/HMOVE hop) and all three draw solid at 60 Hz; when they overlap, P1 alternates them
at 30 Hz — flicker *only* where physically justified. Single failure mode (no room to hop)
degrades gracefully into the embraced flicker.

---

## 20. Mirrored Playfield Kept; Asymmetry From Actors

**Question:** The mirrored playfield reflects the left half onto the right, which doubles
walls and portals and confused early Game 2 playtests. Switch to a true asymmetric
playfield?

**Considerations:**
- True asymmetric PF needs per-scanline register rewrites at exact beam cycles; measured as
  not fitting the cycle-tuned kernel that Game 1 and the Game 2 multiplex depend on
- Sprites and markers are positioned *freely* — they are not mirrored
- Asymmetry the player reads (characters, per-color goal markers, portals at different
  heights/sides) comes from *where things are placed*, not from the background

**Status:** DECIDED (2026-07-15) — **Keep the mirrored playfield.** Get asymmetry from actor
and marker placement, and lay out walls/portals so the reflection *completes* a feature
rather than doubling it (a full-width shelf, or a wall on the mirror axis, reads as one
clean object). Zero extra kernel cost. Revisit only if a specific puzzle genuinely needs a
lopsided *wall* and the kernel has gained room.

---

## 21. Marcus's Identity and Discoverable Feature

**Question:** Marcus (blue square, Game 2's new character) must be mechanically distinct
from Stella (tall, high jump) and Alex (flat, fast, fits under overhangs). What is his
unique feature, and how does the player discover it without being told?

**Considerations:**
- The design document assigns him "balanced… perfect size for medium gaps"
- "Balanced" is not, by itself, a *feature* a player can feel
- Stella's tall body needs headroom to jump; under a low ceiling she bonks and effectively
  cannot jump at all
- Game 1's teaching style is failure-driven and wordless

**Status:** DECIDED (2026-07-15) — Marcus's feature is **fitting where the others cannot**:
a true visual square (12 scanlines — a TIA pixel is wider than a scanline), a walk speed
between Alex's and Stella's, and — the key — a medium jump that works under a *low ceiling*
where Stella's big arc bonks and Alex's fizzles short. Discovered by a level with a medium
gap under a low ceiling: try Stella (bonks), try Alex (falls short), try Marcus (fits
exactly). One failure each, insight owned forever. He is Game 1's silent blue epilogue
figure, now awake (see the wake-up opening in DESIGN-KICKOFF.md).

---

## 22. Presentation / UI Sophistication Grows Per Generation

**Question:** When does the series introduce a proper title screen and an on-screen options
menu (sound on/off, mode select, etc.)? Could Game 1 have a simple menu (Play / Sound /
Red Sky) in its ~80 spare bytes?

**Options:**
- A) **On-screen menu from Game 1** — a minimal Title/Play/Sound/Mode menu
- B) **Console-switch options only in Game 1**, on-screen menus arrive in later games
- C) **No options anywhere** — pure switch-driven throughout

**Considerations:**
- Authentic 4K-era games did *not* have on-screen option menus; options were the console
  hardware switches (SELECT cycles the game variation; the difficulty switches toggle modes)
- Game 1 already does this correctly and period-accurately: SELECT chooses story vs. endless
  (rainbow vs. ember sky), the left difficulty switch adds the level timer, RESET restarts
- ~80 free bytes is very tight for menu state + cursor + input + extra text strings
- On-screen menus historically arrived with larger cartridges — so menu sophistication is a
  natural fourth thing that can grow with the ROM, alongside scale, characters, and audio

**Status:** DECIDED (2026-07-15) — **Option B; UI sophistication is a per-generation axis.**
Game 1 stays switch-driven (authentic, already implemented, and an on-screen menu would
break the 4K aesthetic the series prides itself on). If a *sound on/off* toggle is wanted in
Game 1, the authentic and cheap route is a free console switch (e.g. the B/W–Color switch or
the right difficulty switch), not a menu. Progression: **G1** console switches → **G2** a
proper title screen, still mostly switch-driven → **G3** a real navigable on-screen menu →
**G4** full settings. The menu grows up as the hardware does.

## 23. The Eye Motif — Awareness Made Visible Across the Generations

**Question:** The Game 2 characters gained eyes (two dark pixels — bits turned off in
the sprite) that Game 1's solid blocks never had. Is this just presentation, or a
thematic thread worth deliberately carrying — and how much do we spell it out?

**Considerations:**
- The series' founding thesis (creative-brief.md): "As the hardware capabilities expand,
  so does the characters' awareness of their world." The eyes are that sentence, drawn.
- The eyes were added intentionally (facing + blink, for personality); the *artful* move is
  to let the fiction present them as an awakening rather than a feature — the same
  limitation-wearing-the-mask-of-emergence move the series makes everywhere (Space
  Invaders' lockstep march; Flicker's blink)
- It dovetails with the already-planned Marcus wake-up opening, where his eyes *appearing*
  is the moment he wakes

**Status:** DECIDED (2026-07-16) — **Carry it, subtly.** The eye is the visible index of the
series' awareness arc, and detail *grows* with the ROM (more bits = more awareness), never
shrinks:
- **G1 (4K):** solid blocks, no eyes — blind, unaware, pure existence ("she didn't know why").
- **G2 (8K):** eyes open — they can *see each other*, which is *why* connection is this
  game's theme. Sight = the dawn of awareness. Marcus's eyes appearing = waking.
- **G3 (16K):** the eyes do more (track, react, emote); Flicker exists at the edge of
  visibility, half-aware it is half-there.
- **G4 (ARM):** the eyes look *out* at the player — meta-awareness of the medium itself.

Document it only through the *manuals* — one quiet line each, so a reader of all four joins
the dots without being lectured (Game 2's could be simply "They can see each other now").
Never state the mechanism (that the eyes are unlit sprite bits); let it read as awakening.

## 24. World-Swap Verbs Removed From the Real-Game Skeleton (Re-attach in Act 3)

**Question:** When the Game 2 workbench was cut down to the real-game skeleton
(title + in-order floor flow + between-floor narration, prototype floors removed),
should the world-swap / portal *verbs* (`DoSwitch`/`DoTeleport` and their data)
stay in the code as dead routines, or be removed with the prototype floors?

**Considerations:**
- 128 bytes of RAM total. The narration text kernel needs its RAM state; world-swap
  needs a 24-byte `PFRam` playfield buffer. Both resident at once did not fit.
- A clean skeleton should not carry dead routines pointed at deleted data.
- World-swap is Act 3's mechanic — not needed until then.
- The *capability* does not depend on those specific routines surviving: the F8
  two-bank architecture (byte-identical trampoline stubs + a bank-1 entry/worker)
  is intact, the kernel already draws the playfield from pointers, and the full
  world-swap implementation is preserved in the `game2-workbench` tag.

**Status:** DECIDED (2026-07-16) — **Remove the verbs with the prototype floors;
re-attach world-swap in Act 3.** The skeleton keeps the F8 layout honest (8192
bytes, stubs + bank-1 targets) so Act 3 fills in bank 1 and reconnects the verbs to
the floor framework. **The RAM tension is straightforward to resolve, not a blocker:**
narration (STATE_STORY) and world-swap gameplay (STATE_PLAY) never run in the same
frame, so their RAM can *overlay* the same bytes (a per-state union, a standard 2600
technique) rather than coexist. Not a loss — a deferral with a known fix. See the
`game2-workbench` tag and `games/02-stella-was-together/README.md` for the version map.

## 25. Dual Gravity — a Level Variation, Not an Act; and Act Sizes

**Question:** DESIGN-KICKOFF floated dual gravity (a character walking the
ceilings) first as a candidate Act 2 mechanic, then as "#9's insurance policy."
Decision #18's spatial ladder (wrap → portal → world-swap) left it without a rung,
and it silently vanished from the plan. What is its actual fate? And with ~5KB of
the 8K still free after Act 1, is the 2-3-floors-per-act shape a ceiling?

**Considerations:**
- Not a new *mechanic* so much as a new *arrangement*: Game 1's Quest 2 already
  inverted the whole view; per-character or per-region gravity is that idea made
  local — e.g. a screen split into regions, one side normal, the other
  anti-gravity, so a character on the far side walks the ceiling of the SAME
  platforms everyone else stands on. Every floor is somebody's ceiling; no new
  level data.
- Estimated cost (from the original pitch): ~150-300 bytes — a per-character
  gravity sign, mirrored landing/bonk logic, ceiling home spots, eyes drawn on
  the character's lower edge. The solver must learn a gravity sign per character.
- It composes with the decided ladder rather than competing with it: a portal
  that flips gravity, or a world-swap where world B is world A upside-down
  ("A-normal / B-INVERTED"), were both already sketched in the kickoff.
- Acts: the 3/3/3/1 shape (intro/develop/twist per teaching act) is a floor
  *minimum*, not a budget. Bank 0 has ~0.9KB free with Act 1 complete; bank 1
  has ~4KB reserved for Act 3's world data with room to spare. A floor costs
  ~100-160 bytes (record + homes + colour bands + narration).

**Status:** DECIDED (2026-07-18) — **Kept, as a level variation inside the acts,
not an act of its own.** Acts 2 and 3 may use anti-gravity *regions or characters*
as floor-level variety (the way Game 1 used inversion for Quest 2), subject to the
usual gate: prototype one floor, teach it wordlessly, and the solver must prove it
load-bearing before more floors adopt it. The wrap → portal → world-swap ladder
(#18) is unchanged. Act floor counts may grow beyond 3 where the ROM allows —
pacing (Thomas Was Alone brevity, no filler) is the constraint, not the byte
budget.

## 26. One Goal Mechanic for the Series: Place and Hold

**Question:** Game 1 shipped touch-and-exit goals (a character reaching its marker
vanishes with it; exit-order locks force boost sequencing), while Game 2's totem
floors emerged as place-and-hold (the floor completes when every character stands
on its own home at once; nobody leaves play). Which is the series' goal mechanic?

**Considerations:**
- Place-and-hold keeps every piece on the board: if the order was wrong, the
  player just re-solves — no lock, no denial buzz, no dead character to mourn
  mid-level. Puzzle order *emerges* (the booster naturally finishes last because
  the boosted friend is standing on the result).
- It is the thematically correct ending image for this series: every level ends
  with the characters together on screen, not with them winking out one by one.
- It composes with the home-lamp feedback (#27): steady lamp = held, blinking =
  still to do.
- Backporting to Game 1 simplifies its engine: the exit-order machinery, the
  can't-switch-to-exited gate and the denial buzz all delete; `GoalDone` becomes
  a per-frame "standing on it now" flag. Record byte +73 (the old lock) is legacy.
- All ten Game 1 levels plus both goal variants re-prove under the new rule
  (solver: a reachable STANDING state on one's own goal, at least one character
  solo). Level semantics survive; the boost levels read better, not worse.

**Status:** DECIDED (2026-07-20) — **Place and hold, series-wide.** Game 2 already
plays this way; Game 1 backported (v1.0-rc3-dev, supersedes rc2.1 — hardware
validation is owed again). The manual's YOUR GOAL section rewritten to match.

## 27. Colour Accessibility: Luma Order, Home Lamps, Shape Echo

**Question:** The characters and their colour-matched homes were distinguished by
hue alone (Stella red, Alex green, Marcus blue) at near-equal brightness — the
worst case for red/green colour vision, which the project's own author has. What
is the series' colour-accessibility standard?

**Considerations:**
- The TIA colour byte is hue high-nibble + luma low-nibble: brightness is a free
  redundant channel that survives every kind of colour vision.
- Temporal coding (blinking) and shape coding are fully colour-independent.
- Game 1's locked-goal blink already established "blinking marker = not ready";
  the lamps generalize that language instead of inventing a new one.

**Status:** DECIDED (2026-07-20; palette corrected and unified 2026-07-29; the
world/actor split added 2026-07-29) — a governing rule, then three layers:

- **COLOUR MEANS AGENCY; the world is greyscale.** (2026-07-29, author's proposal.)
  Hue 0 is the neutral ramp, and the world lives there — sky, platforms, the mark.
  Every hue on screen therefore belongs to something with a will: the characters,
  and their home lamps (a home is a character's *intent*, which is why the lamps
  were already in character colours). This splits two jobs onto two channels, and
  **neither one asks the player to tell red from green** — the failure mode this
  whole decision exists for:
  - *Colour* answers **"is this an actor?"** — anything not grey. Red/green colour
    vision still separates coloured from neutral even when it cannot name the hue.
  - *Luma order* answers **"which actor?"** (below).

  **Luma budget.** The characters own six of the TIA's eight levels (2/4, 6/8,
  C/E), leaving 0 and A for the world, so the world takes exactly those: sky ramps
  0 → 8, platforms sit at A. Every character then differs in brightness from the
  ground it stands on, whoever it is. Verified in Game 2; the repaint also caught
  a live collision, tan platforms at luma C against Alex's idle luma C.
  Residual, and accepted: a *gradient* sky must cross someone, so Marcus fades in
  the mid sky and Stella in the low sky. Those are reduced contrast, not
  invisibility — hue still separates, because the sky is neutral and they are not.
  Any new sky palette must be checked band-by-band against the character lumas.

  **The arc.** This is #23's awareness thread made global rather than a fifth
  progression axis. G1-G2 the world is inert and grey; **G3** the corruption gets
  colour — something else is alive, and it is wrong, announcing itself by breaking
  the world's own rule; **G4** the world itself gains colour, because it wakes up.
  The game named *Stella Was Aware* is where the world becomes aware.

  Consequence for per-act sky palettes (Game 2 README, "altitude as the progress
  bar"): the sky **brightens as you climb**. Altitude on the luma channel is both
  more literal than a hue shift and the only version of it the author can see.

- **Luma order:** in any state, Alex is the brightest character on screen, Stella
  mid, Marcus darkest. **One palette, identical bytes in both games** — a
  character keeps its colour across the boxed set (2026-07-29; author's call:
  "I would prefer the colours to be the same across the games"). Any future
  per-game colour progression must be a *deliberate* mechanic or arc, not drift,
  and is doubted anyway on the grounds that it is hard to perceive across games
  played apart.

  | | dim (idle) | bright (active) |
  |---|---|---|
  | Marcus (hue $8) | `$82` | `$84` |
  | Stella (hue $3) | `$36` | `$38` |
  | Alex   (hue $C) | `$CC` | `$CE` |

  Stella is hue $3 — the red `design-document.md` specifies as `$30`. Game 2 had
  drifted to hue $4; Game 1 was right.

  **The active boost is +2, and +2 is the hardware maximum.** The ordering must
  hold for the *mix that reaches the screen* (one bright character plus the
  others dim), not merely within the bright table and the dim table separately.
  Three characters need dim tiers ≥ 4 luma apart, and the TIA gives 8 usable
  steps, so any boost above +2 lifts the active character onto its neighbour's
  luma. Exhaustive search over all assignments confirms no valid scheme exists
  at +4 or more, and that no scheme keeps every gap ≥ 4 (the tightest pair is
  Marcus-active Marcus/Stella, 2 apart).

  *The bug this replaced:* the original tables ($4A/$CE/$86 bright over
  $46/$CA/$82 dim, active +4) were ordered within each table but collided on
  screen. With Stella controlled she and Alex were **both luma A**; with Marcus
  controlled he and Stella were **both luma 6**. Two of the three states were
  colour-blind-unsafe — precisely the failure this decision exists to prevent —
  and it survived because the tables were only ever read down their columns.
  Verify the mixes, not the columns.

  "Which character am I controlling" therefore rests on the redundant channels
  rather than on luma: the active character owns the never-flickering P0 slot,
  wears the wide-awake eyes, and its home lamp blinks fast (Game 1: it is simply
  the one that answers the stick, plus the fast lamp).
- **Home lamps:** a vacant home blinks (slow), the CONTROLLED character's vacant
  home blinks FAST, a held home shows steady. Blink = to-do list; fast = "this
  one is yours"; steady = done. Game 2 builds a per-band COLUPF table in RAM each
  frame (overlaying the text kernel's TPtr, a #24-style per-state union); Game 1
  drives its goal missiles' visibility the same way.
- **Shape echo:** where home markers are geometry, their width matches their
  owner's body — Game 2 Floor 1's middle (Alex) ledge is double-wide. Game 1's
  missiles are capped at 8px by hardware; luma + lamps carry it there.

**AMENDMENT (2026-08-13) — the lamp's honesty rule.** A home lamp paints its
whole playfield BAND, so a home must BE its band's content: Act 2's floors
keep to the rule that the tinted feature and the home zone coincide — "the
whole shelf" (F4's Alex, F5/F6's Marcus), "either mirrored twin" (F4's Marcus
ledges, F6's Alex ledges — one zone spanning both, the Floor-3 pattern), or
"both guard lintels" (F5's Alex) — and never a *slice* of a tinted feature,
which would promise more home than the test grants. Bands are per-floor
distinct per character (three homes, three bands); this ruled out
ground-level homes outright, because band 11's content is the whole floor.

## 28. Title & Screen Design Language Across the Series

**Question:** Game 1's title (big rainbow STELLA on black) reads beautifully;
Game 2's original title set "STELLA WAS TOGETHER" in the small 3x5 narration
font and was hard to read. What is the series' title system — and what single
visual element ties all four games together as their presentation grows?

**Considerations:**
- Each game's identity is one word: ALONE, TOGETHER, JOURNEY, AWARE.
- The big 7-row STELLA logo is already the series' strongest mark; the 3x5
  pipeline font is for sentences, not signage.
- Per #22, UI sophistication grows per generation (G1-G2 switch-driven, G3 a
  real navigable menu, G4 full settings) — the title screen should grow the
  same way without losing the mark.
- The narration screens' voice — small white text on black — is the one thing
  that should NOT grow: the world gains fidelity, the narrator does not age.

**Status:** DECIDED (2026-07-20) —
- **The mark:** every title = the big STELLA logo, with the game's one word set
  small beneath. The BACKDROP evolves with the ROM: G1 a black void (4K,
  existence), G2 a grey dusk gradient (implemented: logo ported from G1,
  TOGETHER in small white beneath), G3 may add breadth/motion, G4 whatever the
  ARM earns.
- **The mark's colour — revised 2026-07-29.** It was the Atari rainbow. Under
  #27's colour-means-agency rule a rainbow mark is colour used as decoration,
  which is the exact habit the rule breaks — and spending the rainbow on Game 1
  wastes it. So the mark is lit in the neutral ramp (`$08,$0A,$0C,$0E,$0C,$0A,
  $08` — the rainbow's per-row banding transposed into the channel every player
  can see) for **Games 1-3**, and **BLOOMS into the full Atari rainbow in Game
  4**, when the world itself gains colour. This supersedes "the mark itself never
  changes": it is stronger for changing exactly once, at the end. A thing that
  never changes is a rule; a thing that changes once is an event — and this one
  lands on the game about becoming aware.
- **The constant thread:** narration/act screens stay small white-on-black
  text in ALL four games — the series' connective tissue.
- **Menus:** #22 unchanged. G1's switch-driven title is the homage and stays.
- **Done (2026-07-29):** G1's own small "ALONE" subtitle now ships. The byte
  diet that paid for it: the touch-and-exit era's exit-order lock byte was
  still sitting in all ten level records, dead since #26 (+10 bytes), and the
  title's subtitle feed loops its paired scanlines instead of open-coding
  them (the story kernel open-codes both lines only because it does per-line
  row bookkeeping between them; the title has none). G1's title is now the
  same five-zone shape as G2's — 40 + 112 (mark) + 8 + 12 (word) + 20 = 192 —
  so the mark sits in the same place on screen in both games, over a black
  void in G1 and a dusk sky in G2.
- **Consequence: Game 1 is nearly full** — 27 bytes free after the band-12 fix
  gave some back. **Amended 2026-07-30:** the original wording, "closed to new
  features", was too blunt and the author pushed back correctly. A NEW FEATURE
  and a CONSISTENCY FIX are not the same commitment:
  - A *new feature* adds something the series never promised. Game 1 is closed
    to those, and #22's whole argument is that its presentation is supposed to
    be the constrained one.
  - A *consistency or expectation fix* pays down a promise the series has
    ALREADY made — one mechanic (#26), one palette and one feedback language
    (#27), one mark (#28). Those are never out of scope. If one does not fit,
    the answer is a byte diet, not a dropped fix; the alternative is a boxed
    set whose four games quietly disagree with each other, which costs more
    than the bytes do. Every diet so far has been paid for by deleting
    something already dead (the exit-order lock, the pre-loop prefetch).

## 29. The Fourth Character — Flicker's Blink as Sprite Budget, and Phase-by-Contact

**Question:** Flicker (circle, joins mid-way through "Stella's Journey") is defined
by being visible only every other frame. How is a FOURTH character drawn on the
TIA's two players without wrecking decision #19's guarantee that the character you
control never flickers — and what, mechanically, is Flicker's gift?

**Considerations:**
- #19's arrangement (P0 = the active character, solid; P1 time-shares the two
  inactive ones) does not extend to four: P1 would carry three tenants at 20 Hz,
  well below fusion, and read as strobing rather than as flicker.
- The series' signature move is to let a hardware limitation wear the mask of
  emergence — Space Invaders' lockstep march, the eyes as awakening (#23). Flicker
  is the purest available case: the 2600's real multiplexing artifact, made a
  person. Drawing its blink as a deliberate *effect* would waste that.
- The brief gives Flicker passage through *"unstable" barriers* specifically, not
  through all matter — level-design control for free, and it dovetails with Game
  3's corruption zones, which are already the series' first antagonist force.
- Standing on a friend already means *lift me* (Game 1 levels 6-7, Game 2 Floor 1).
  The series escalates by giving an old verb a new meaning, not by adding verbs.

**Status:** DECIDED (2026-07-29, to be validated when Game 3 prototypes) —

- **The register arrangement — Flicker's fragility PAYS FOR the fourth sprite.**
  - *Flicker inactive:* P0 = the active character, solid (#19 holds unchanged).
    P1 three-way shares the rest, so Flicker — last in the rotation — is simply
    the blinkiest thing on screen. Its nature is arithmetic, not a drawn effect.
  - *Flicker active:* P0 = Flicker, drawn every other frame BECAUSE THAT IS WHAT
    IT IS. The alternate frames fall free, and go to an inactive character.
  This is an explicit, documented **exception** to #19 rather than a violation:
  the rule exists so the player can track what they control, and being hard to
  hold onto is precisely what controlling Flicker should feel like. It is also
  opt-in — you chose to pick Flicker up.

- **The mechanic — phase by contact.** Flicker passes through unstable barriers.
  A character STANDING ON Flicker phases too: both blink, both pass. The lift
  becomes a loan of identity, which is the whole series' thesis performed in one
  input the player already knows.
  - This needs **carry physics** (the rider moves with the base), which the engine
    has never had — stacking is currently one-way, the stander merely treats a
    head as a surface. Game 3's 16K and Game 4's ARM have the room; the solver
    must learn it too. Accepted as real work, not a footnote.
  - Contact IS the limit. No phased state persists after stepping off, so the
    power cannot leak into puzzles it was not invited to.

- **Why this mechanic and not another:** #11 has Flicker sacrifice itself *to hold
  the way open*. If Flicker's gift is phasing through solid matter, then holding a
  way open **is** staying phased inside a wall, forever. The mechanic and the death
  resolve into a single image the player will have spent a whole game learning to
  read. Nothing has to be written to explain it.

**AMENDMENT (2026-07-29) — carry is FLICKER'S, not the world's; stacks fuse.**

The original entry said carry physics, unqualified. That was wrong, and the author
caught it: *"if not in Game 1, or Game 2, then why in Game 3?"*

The distinction that matters is **adding an ability versus contradicting a learned
rule.** Every previous addition was additive — Alex slips under, Marcus fits, wrap and
portals arrive — and nothing the player already knew became false. General carry is not
like that. Since Game 1 level 6 the player has learned *stand on a friend, and if the
friend walks away, you fall*. Turning that into "you ride along" in Game 3 does not add
knowledge, it **invalidates** knowledge, silently, with no channel to announce it. The
series teaches wordlessly, so a silent reversal is not a teaching problem to solve — it
is a design error to remove.

So:

- **Only Flicker carries.** Standing on Stella, Alex or Marcus behaves exactly as it
  always has: the platform walks out from under you and you drop. Standing on **Flicker**
  carries you, because Flicker is half-present — you sink into it rather than resting on
  it. Nothing the player knows is contradicted. Carry stops being a physics change and
  becomes a property of a new character, structurally identical to Alex's flatness and
  Marcus's fit. It also tightens Flicker's gift into ONE idea instead of two that happen
  to arrive together: **ride me, and while you ride me, we both phase.**

- **A stack containing Flicker fuses into one body** (author, 2026-07-29). Not carry
  propagating upward — *fusion*. If Flicker is anywhere in the stack, every character in
  it moves as a single object and phases as a single object, and any member can drive.
  This is a mechanic, not a physics simulation, and it is the right one: the series is
  about connection, and here connection literally makes them one thing. It also makes the
  STACK'S SILHOUETTE the puzzle piece — Stella tall, Alex wide, Marcus square, Flicker
  small — so *who* is in the stack and *in what order* decides what gap the fused body
  fits through. That is a large, cheap puzzle space opening exactly where Games 3 and 4
  need one, and it is the reason the cast caps at four (#30): a four-stack is the maximum
  expression, and there is nothing after it.

- **The blink is the teaching signal, and it is free.** When someone stands on Flicker,
  BOTH blink; in a fused stack, ALL of them blink. Unmissable, instantaneous, wordless,
  and temporal rather than chromatic so it survives any colour vision (#27). The gift:
  four characters on two players *must* be multiplexed anyway, and a stack is vertically
  contiguous — the arrangement the hop machinery draws best. So the fiction (they are
  half-there, together) and the hardware fact (four bodies, two players) are the same
  thing. The signal costs nothing because the hardware was going to do it regardless.
  This is the series' standing move — a limitation wearing the mask of emergence.

- **How it is discovered.** The input is already owned: standing on a friend has been in
  the player's hands since Game 1. Nothing new is being taught except that THIS friend
  answers it differently — the #21 pattern exactly, same input, new outcome, found by
  trying. The teaching floor: a barrier no one can cross; Flicker walks through it (the
  player learns phasing at once); Flicker cannot finish alone, so someone must reach the
  far side; each other character fails against the barrier, one failure each; and then
  the player stands someone on Flicker — a move they already have — and walks it
  through. Keep that floor SMALL: two characters, one barrier, nothing else, so the state
  space is minutes rather than luck.

- **Narration never explains mechanics — series-wide, and load-bearing here.** Game 3 has
  16K and could afford to tell the player. It must not. Narration carries story; mechanics
  are taught by failure (#21, and Game 1 throughout). Written down explicitly because the
  temptation arrives precisely when there is ROM to spare. The same rule kills speech as a
  teaching channel: **AtariVox** is a third-party accessory most players will not own, so
  it may add flavour or optional save state, never information the game needs — the same
  reasoning that made narration hybrid in #2. No single channel may be load-bearing.

**To prototype before committing** (the usual gate, #25): stack detection each frame; the
fused body's collision profile; and the rule for what happens when the fusion ends inside
solid matter. That last one is not a loose end — it is the ending. If a fused stack must
clear the wall before it un-phases, then Flicker choosing to stay behind, holding the way
open, is #11's sacrifice expressed in the mechanic the player has used all game. The
solver must learn all of it, and that is likely a larger job than the ROM change.

---

---

## 30. The Playable Cast Caps at Four

**Question:** #3 sets the progression at 2-3-4-5+ and describes Game 4 as "5+
characters including original echo characters." Does a fifth PLAYABLE character
ever arrive, or does the cast stop at four?

**Considerations:**
- Two independent limits converge on four. The TIA has two players, and four
  bodies on two players is already the crunch that makes Flicker's blink
  load-bearing (#29) — a fifth has nothing left to ride on. And Down+Fire cycling
  is comfortable at four and tedious past it (#22 puts a real navigable menu in
  Game 3, which is where character select may want a better affordance anyway).
- The echoes are explicitly observe-but-never-touch (#6; brief §181) — scenery
  with presence, not a roster. So the cast already stopped at four; #3 simply does
  not say so, and its "5+" reads like a fifth playable character is planned.
- Game 4 runs on an ARM coprocessor, so hardware would NOT cap it there. The cap
  therefore has to be a design commitment, or it will quietly erode.

**Status:** DECIDED (2026-07-29) — **four playable characters, series-wide.**
Stella, Alex, Marcus, Flicker; nobody else is ever picked up. This **amends #3**:
its "5+" counts echoes, which are not playable. Game 4 grows in *awareness*, not
headcount — which keeps every game's growth axis distinct and legible: spatial
scale (#18), UI sophistication (#22), the eye motif (#23), and cast (#3, closed
here at four).

---

## 31. The Form of Home Evolves With the Cast

**Question:** A home is a small 8x6 missile PAD in Game 1 and the tinted LEDGE
itself in Game 2. Should the two be unified, or is the difference the world
evolving?

**Considerations:**
- What matters is already identical. The mechanic is one (#26: place and hold,
  stand on your own colour and stay) and so is the feedback language (#27:
  blinking means to-do, fast blinking means yours, steady means held). In both
  games the action reads the same — *stand on the coloured thing that is yours*.
  Only whether that thing is a pad ON the world or a piece OF the world differs,
  which is the least load-bearing layer of the three.
- **The difference is forced, and forced at exactly the right place.** Game 1's
  model works only because two characters map onto two player registers: Stella's
  marker is M0 and takes COLUP0, Alex's is M1 and takes COLUP1, one each, stable.
  A third character has nowhere to go — and in Game 2 COLUP0 is the ACTIVE
  character's colour, which changes the instant you switch, while COLUP1 changes
  mid-frame at the P1 hop and again every frame under the flicker. A missile
  would wear whichever character happened to own that register. Three
  independently coloured markers do not exist on this hardware, so the colour had
  to move into the playfield. The form changed at precisely the step where the
  cast grew from two to three, and cast growth is the series' own axis (#3).
- **Additive, not contradictory** — the test #29 turned on. Carry physics was
  rejected because it would make something the player had learned FALSE. Nothing
  here does: Game 2 simply has no pads, the rule is unchanged, and the action is
  unchanged. Re-learning a shape is not the same as un-learning a rule.
- #27 already conceded the difference in passing — *"where home markers are
  geometry, their width matches their owner's body… Game 1's missiles are capped
  at 8px by hardware"* — without ever saying why, or that it was meant.
- Unifying is not a trade-off with a price. Game 1 → Game 2's model needs a
  12-byte RAM colour table plus kernel work against 27 free bytes; Game 2 →
  Game 1's model is impossible per the register argument. One direction is
  unaffordable, the other unavailable.

*Amended 2026-11-29 by #68: Game 1's home is now drawn set into its platform,
so it looks like Game 2's and Game 3's. The author found the pad too
different from the other games' homes. The hardware reasons below still
hold, and Game 1 still draws its home with a missile.*

**Status:** DECIDED (2026-07-30) — **keep the difference, and promote it from
accident to intent.** The form of home is a per-generation axis like spatial
scale (#18), UI (#22) and the eyes (#23):

- **G1 (4K):** home is a MARK ON the world — something placed there. The world
  is too simple to mean anything by itself.
- **G2 (8K):** home is a PLACE IN the world — the architecture itself is yours.
  The world has become able to hold meaning. (Author: *"gives a feel the world is
  opening up."*)
- **G3 (16K):** OPEN, but the world extends and scrolls, so home plausibly
  becomes a DESTINATION you travel to. The game is called *Stella's Journey*.
- **G4 (ARM):** OPEN. The world gains colour everywhere (#27), so "coloured =
  home" stops being distinctive and the idea has to become something else.

G3 and G4 are recorded as questions waiting, not as a plan quietly hardening —
decide them when those games are prototyped, against whatever the cast and the
hardware turn out to need.

**How it is told:** through the MANUALS, one quiet line each, exactly as #23 does
for the eyes — never stated in ROM. The author's point stands: this arc is only
legible to someone who reads the manuals, and that is not a weakness but the
period-accurate answer. Atari games told their stories in the manual precisely
because the cartridge could not, and a series *about* four generations of
hardware should be honest about that. A player who never opens the manual loses
nothing playable; the mechanic and the feedback carry the game on their own.

## 32. The Proof Rig Is The Product — and What an Audit of It Found

**Question:** Two games, two hand-written re-implementations of the same physics
in `check_levels.py`, ~1200 lines of duplicated model code, and a decision log
that asserted "one goal mechanic for the series" while the two ROMs implemented
two different ones. Game 2 has features Game 1 lacks (clock, timer, end state,
music) even though every per-generation axis in this log claims they *grow*.
And the READMEs' free-space figures, which gate the Act 4 plan, were wrong.
What is the series' actual standard here — and does it survive its own claims?

**Status:** DECIDED (2026-10-10) — **Keep both games; converge them; do not
rewrite.** An audit found the *code* was in good shape and the *claims* were
not. The solvers, the negative proofs and the art audits are the asset; every
defect was a missing check or a stale sentence, not a design flaw. A rewrite
would have thrown away the rig and re-earned every bug it has already caught.

Three things changed as a result:

**1. There is now ONE goal rule, and Game 1 has the tighter one.** #31 claimed
Game 2's `AtHome` "is Game 1's `CheckGoals` rule exactly". It was not: Game 1
tested a box *overlap* against a 3du pad, accepting any standing height in an
11du window — eleven surfaces could each count as home, and only the level data
kept that honest, which is the exact fragility `AtHome` was written to kill. And
Game 1 is the game a player meets *first*. Game 1 now uses Game 2's exact-height
test. It cost nothing: two compares became one, so the tight rule is 8 bytes
*cheaper* than the loose one, and Game 1 went from 21 free bytes to 29. The pad's
stored byte still means the pad's top, so no level data moved.

**2. The solver must read the ROM, and must prove it did.** Three ways it
wasn't:

- **`SpeedHalfTbl` was never read.** Marcus walks 1.5px/frame; the solver
  modelled him at 1.0. Under-approximating a real speed means every "he can't
  make it" conclusion was drawn about a slower character than the ROM's. States
  now carry frame parity, exactly as `WalkSpeed` uses `FrameCtr`.
- **Per-floor tables were indexed past their ends.** `FloorPortL`/`FloorPort2L`
  were 6 entries and `NUM_FLOORS` is 9. The ROM read past them by luck (the bytes
  that followed were leading `255`s, so it bailed correctly). The solver read
  `FloorPort2L+6`, found `0` instead of the `255` sentinel, and invented a portal
  column at x=[0,8) on three floors that have none — one that drops a body at
  feet 56, which is Alex's home height on two of them. A phantom edge in a proof
  graph is worse than no proof. Tables are now padded, and `check_levels.py`
  asserts every per-floor table has room for `NUM_FLOORS` entries by measuring
  to the next symbol — so the next table added is checked for free.
- **The lamp band table was never audited, and was WRONG.**
  `FloorBandByChar` is authored a row per character (Stella's nine floors, then
  Alex's, then Marcus's) but `PrepSprites` indexed it `char*3 + floor`. Correct
  at three floors; wrong the moment there were nine. Stella read her own row by
  luck — her row occupies indices 0–8 — while Alex and Marcus were tinted from
  *her* bands. **17 of 27 lamps were painted at the wrong height**, on every
  floor. The lamp is #27's entire colour-blind-safety story: the one piece of
  feedback that tells a player whose home is whose, without colour vision. It
  had been lighting up the wrong ledges, in the wrong colours, since Act 1.
  Two table entries were also simply wrong (F6 Stella and Marcus). Fixed with a
  `MulNine` stride table, and `check_levels.py` now audits that each lamp band
  contains its home's *surface* and that a floor's three bands are distinct.

**3. The documents now state what is true.** Game 2's README said bank 0 had
11 bytes free and used it to justify "Act 4 will need a diet first". It has
**408**. Game 1's said 19; it had 21 and now has 29. Level records are 73 bytes,
not 69. A series whose founding thesis is *hardware capability grows with the
cartridge* cannot ship docs claiming a generation is fuller than the one before
it.

**Still open, and deliberately so:** Game 2 has no clock, no timer, no
`STATE_WIN` and no music — four things Game 1 has. #22 and the audio addendum
both describe these axes as growing. Either restore them (there are 408 bytes
and a whole idle audio channel) or amend #22 to say the axis is non-monotonic.
This is an authoring decision, not an engineering one, and it is not made here.

**The rule this establishes:** every table the solver reads is asserted to
exist and to be long enough; every claim in these docs about bytes, rules or
behaviour is checked by the build or measured from the ROM. A proof you cannot
re-derive is a comment, and this repo has enough of those.

### Amendment to #32 — the clock is back (2026-10-10)

The open question #32 left — *restore Game 2's clock, or amend #22 to say
the UI axis is non-monotonic?* — is answered **restore**, because the audit
showed the missing clock was not a neutral omission. It was the reason Game 2
*felt easier* than Game 1 despite shipping twice the geometry: the 4K game
clocks every level and the 8K game had no time pressure at all. A later,
roomier cartridge that is strictly more forgiving than the earlier one is
the series' thesis running backwards.

Armed by the left difficulty switch, as Game 1 arms it: 45 seconds a floor,
and at zero the floor starts over. No new state machine, no fail screen, no
menu — #22's "mostly switch-driven" holds.

**One deliberate divergence from Game 1.** G1 signals urgency by creeping the
background toward red. G2 does not, and cannot: #27 gives hue to agency, and
in this game every hue on screen belongs to something with a will. A red sky
would put colour on the one thing that must not carry it, and would collide
with the ember title cue players already learned in Game 1. So the world
instead goes dark — the gradient loses up to four luma steps over the last
sixteen seconds, one per four, and can reach black without ever borrowing
into the hue nibble. Same information, same register (a wash becoming a
deadline), in the vocabulary this game already speaks. The platforms stay at
luma A, so a fully-dimmed floor is still perfectly readable.

Cost: 77 bytes of bank 0 and 3 bytes of RAM, against a bank 0 that turns out
to have had 408 free rather than the 11 the README claimed. The
completion beat's duplicated sky loop was folded into `BuildSky` while the
clock was being wired in, which paid for about a third of it — one sky
painter now, so the world cannot pop back to full brightness for the beat it
just ran out of.

## 33. Every Character Has a Puzzle — and How We Know

**Question:** The 4K game "felt easy", and the author could not say why: the
levels were not short (median four moves, same as the 8K game), the physics
had not been softened, and the boosts worked. What was actually wrong?

**Status:** DECIDED (2026-10-10) — **measured, fixed, and made a standing
check.** The problem was not length. It was that *in all eight two-character
levels, at least one character's home sat on the ground floor.* With six
collision boxes and goals placed where the geometry happened to leave room,
the floor was the path of least resistance, so in every single level half the
cast walked right and stopped. The level was a puzzle; one of its two
participants was not playing it.

This is now the series' standing difficulty metric, because it is the one that
caught the fault:

> **Every character in every level must have a route that is a climb.**
> `check_levels.py` reports any home whose standing surface is the floor.

Fixed in L3, L5, L6, L7, L9, L10. Three levels became genuinely cooperative as
a side effect rather than as a plan — L5's Alex turned out to need a boost, L7
got back the "he is the one who goes home last" its own comment promised, and
L9's Stella needs his back. The lesson generalises: **a level's stated intent
is a hypothesis, and the solver is how you test it.** Two level comments
described a co-op beat that the geometry did not actually contain.

**Still open.** L4's Alex is on the floor and resists the same technique: its
pillar spans du 40–80, which walls Stella out of the right half of the screen,
so she can never boost him there, and he rises only 10du. It needs the
geometry restructured rather than a goal moved. The alternate goal placements
also need a pass — they have been kept *working* but not always *hard*, and
half of all playthroughs pick one.

**Resolved 2026-11-25 — see #35.** L4's Alex has a climb, L1's alternate
light no longer sits on the floor, and the floor rule is a build failure in
Game 1's checker. It had never been in it: #33 describes the check as
standing, and the checker could not fail on it, which is how three floor
homes survived a commit titled "every goal in both variants is now a climb".

### The upside-down flip is flavour, not complexity

Worth stating plainly, since it is the one thing that looks like depth and is
not: Quest 2 flips the *view*, not the geometry. Physics, solution and route
are byte-identical, so it adds no puzzle at all — only a demand that the
player mentally re-invert a layout they have already solved. That is a real
cognitive task and it is good flavour; it is the 4K cartridge buying a second
playthrough out of nearly free bytes, and it should never be counted as
complexity when judging a game's difficulty. **The alternate goal placements
are the same species**: they move the destination without changing the
problem.

## 34. Where the Series Goes After Game 2 — Switches, Rooms, and the Shape of G3

**Question:** The author wants each generation to feel larger than the last, and
was reaching for procedural generation (a Pitfall-style idea) to get there. Is
that the right axis, and is there anything else worth building?

**Status:** DECIDED (2026-10-10) — **no runtime procedural generation; yes to
a switch verb; yes to rooms; generation belongs in the designer's hands, not
the cartridge.**

### Runtime generation is the wrong tool for this series

It works directly against what makes the series distinct. A randomly generated
layout has no *intended solution*, so there is nothing to deduce — the player's
job becomes execution ("can I make this jump") rather than discovery ("what is
the solution"). That buys volume by trading away the one thing the series is
for. It also feels *bigger* while being emptier, which is the wrong trade.

**The synthesis is already written in #14**: *"the solver enables the
generate-offline / validate / hand-curate / bake-as-data pipeline if generated
levels are ever wanted — generation happens on a modern machine, never in ROM."*
That is the honest version of the idea. `check_levels.py` is now a genuine
level-space search engine: it can prove a layout completable, measure its
playability margin, and prove whether its verb is load-bearing. Point that at a
parameterised generator, discard the boring candidates automatically, and
**hand-curate the survivors into authored puzzles** — puzzles a human chose
because the margin report said they were good.

That is the G3 axis. It scales with the cartridge by requiring **zero runtime
bytes**, and it is the one thing this project can do that nobody else on the
platform can, because the rig exists.

### The switch: a fourth axis, and the first stateful one

Acts 1–3 are all **stateless** — you may always wrap, always portal, always
swap. A switch (a lever, a button, a plate) is the first mechanic that
**persists a change**:

| Act | Verb | Kind |
|-----|------|------|
| 1 | wrap | spatial rule |
| 2 | portal | linked space |
| 3 | rift | change space |
| 4 | **switch** | **change the geometry over time** |

It is also nearly free: "the switch moves a wall" is *literally* Act 3's
machinery — `SwapWorld` already repoints `PF1Ptr/PF2Ptr/PlatPtr` at alternate
pages of the same record. A switch is that pointer swap triggered by the
player instead of by a rift. New semantics, almost no new code.

**Deliberately stationary, not portable.** Atari's *Adventure* uses a golden
key: an object you pick up and carry, which makes its puzzle a *fetch* quest
with an inventory and a question of who is carrying it. A switch has no
inventory and no carrying — it is a *causal* change, and all three characters
can work it. Same "something opens" surface, different puzzle type, and the
stationary form is the one that fits a three-character cast. **Switch, not
key.**

**And it gives Flicker a job.** G3 introduces him as a character who exists
only every other frame. A switch that responds only while he is standing on it
turns that fragility from a story beat into the puzzle itself — the one being
whose "off" phase is the mechanic. That is a far stronger reason to want him
than the one currently in the brief.

**Explicitly rejected: the mobile carrier.** *Adventure*'s dragon is a creature
you enter and are carried by. Our portal is the same *idea* but static; the
mobile version is not wanted. It converts the puzzle from deduction to timing —
waiting for a ride rather than working out a route — which is a different game,
and it reads poorly without a framebuffer. Linked space is already covered.

### Rooms, not scrolling

*Amended 2026-11-28 by #65: rooms join by gates as this says, and each room
is also tall and scrolls up and down. #18 and this section were each half right.*

The homage game's later levels scroll. That is not reachable here, and *Adventure*
shows it is not necessary: it never scrolls. It is three fixed screens joined
by gates, and it feels like a world anyway. The engine already has this
mechanism — `LoadFloor` repoints the plane and box pointers at a different
record — so **a floor is already a room; it just is not presented as one.**

G3 should formalise it: a visible gate the player walks into, a hard cut, and a
distinct silhouette per room. Adventure made each room instantly identifiable
by **colour**; decision #27 gives hue to agency here, so that channel is
unavailable and the work must be done with geometry instead — distinct
silhouettes, plus the per-act sky gradient already on the todo list.

### Unlocked: mirrored levels are now testable

#13 rejected flipping *geometry* on the reasoning that "flipping geometry
breaks jump-chain solvability". That was an **assumption**, made when checking a
mirrored level meant hand-solving it. The solver now proves a mirrored layout
per character, with margins, in seconds. So a mirrored variant is not
known-impossible — it is *testable*, which makes it a cheap source of a
genuinely different puzzle that looks the same rotated. Still impossible in
G1 (a second record is 73 bytes against 29 free — which vindicates reading the
flip as a 4K accommodation), but comfortable at 16K with four banks.

## 35. The Rest of the Honesty Rule, a Joint Proof, and the Relay

**Question:** The 4K game is to be pushed as far as it goes before Game 2
grows past it. Step one was small on paper — give L1's alternate and L4's
Alex a climb, enforce #33's floor rule, and try one relay level. What did
the checker not know about its own levels?

**Status:** DECIDED (2026-11-25) — **measured, fixed, and made a standing
check — but not yet played.** Every level was re-proven two ways (the
shipped checker, and an independent per-frame search that allows full air
steering); none of it has been playtested in Stella or seen on hardware.
The levels are provisional until the author has played them.

### The checker only proved one direction

#17's rule is "what is drawn solid must BE solid". `check_art` checked
every collision box is drawn. It never checked the reverse, and the
playfield is mirrored: **a box added on one side of the screen is drawn on
the other side too.** The redesigns since rc1 — rc2's shelves, then #33's
"give every character a puzzle" — added one-sided boxes to symmetric art,
and five levels came to draw blocks that were not there:

| Level | What was drawn and not solid |
|---|---|
| L3 | the right-hand shelf (px 96–119) and the left low block (px 28–43) |
| L5 | the whole left platform (px 4–35) — where both shapes woke |
| L6 | the left mirror of the right ledge (px 16–31) |
| L9 | the left mirror of Alex's step (px 12–27) |
| L10 | a second tower, shelf and step: du 56–80 across most of the screen |

rc1's levels were symmetric and had none. Two of them were worse than
cosmetic. **L3 woke Stella one double-line inside the shelf and the pillar
at once**; her first press clamped her through one of them (a body inside
a box is pushed to that box's far edge), and that push was the level's only
route to her home. **L5's proof depended on the same push:** Alex had to
land on the platform with his head inside the overhanging ledge, and a
press carried him out of it. RC2.1's "global overlap scan" had been a
one-off; nothing re-ran it after the geometry moved.

### What the checker runs now

Five proofs on every level and both goal layouts, any one of which fails
the build:

- **DRAWN IS SOLID, both ways.** Every box is drawn, and everything drawn
  where a body can reach is a box. Scenery entirely above the highest
  point any body can occupy is left alone — L2's far-off structures are
  meant to be looked at.
- **NO EMBEDDING.** No stance on a box overlaps a slab (the overlap scan,
  as a build check). A shape perched on a friend's head beside a slab is
  the residual RC2-NOTES.md already records and is not tested.
- **CLIMB.** No home stands on the level's lowest surface (#33). The floor
  is the level's floor, not the surface a shape wakes on.
- **ONE-WAY.** Each shape holds its home, at least one of them alone.
- **RELAY.** When neither can, `joint_plan` must play the level start to
  finish.

`--joint` runs the joint search on every level; it found a bug in the
search on its first full run (L3: it assumed a friend's head always catches
a jumper, forgetting the friend can simply stand elsewhere).

### The relay: a class of level the engine had always played

The one-way rule needs one shape to finish entirely alone, and its helper
only stands where it could have walked unaided. Neither can see a level
where **each shape's home is reachable only from where the other one ends
up** — the second helper has already been helped. Such a level failed as
"no workable hold order", although the engine plays it perfectly well.

The joint search plays instead: both shapes standing, either one may walk,
jump or step off in one direction, land on the other's head (the base must
be able to walk to a spot that catches it, and nothing may come to rest
inside a slab), walk along it, and leave again. Every edge is a real
sequence of inputs, so a found plan is a solution. Not modelled, which can
only cost solutions: steering mid-air, switching while both are airborne,
and a base walking out from under a rider.

A relay is the place-and-hold answer to the order-locks #26 removed. The
order is not enforced; it is the only way, and the player finds that out.
It is the cheapest gameplay in the cartridge: zero bytes.

**L8 "Steps" and L10 "The Exit" are relays now** — 4 moves, and 7 for the
finale's longest plan. A first L8 was not one: from its tower top Stella
could reach the perch alone, and the exact search said so.

### A rule for level art, learned the hard way

- **A shape can stand on a ledge with ONE pixel of overlap.** Measure every
  "she can just reach it" from a ledge's last pixel, not its middle.
- **Sky matters as much as ground.** Alex is 16 px wide; if the gap between
  two overhead slabs is narrower, he cannot jump there at all. L5's right
  side had 13.
- **Waking beside a band-9 ledge's right edge makes the first press-right
  push a shape through it.** Spawns go clear of the ledge, not under its lip.
- **Anything off the mirror axis needs its twin** or the art must be
  symmetric. The checker enforces it; a level is now 6 boxes *including*
  twins, which is the real budget.

### What changed, level by level

| Level | Change | Kind now |
|---|---|---|
| 1 Awakening | the alternate light was on the floor: the block grew a column and the light sits on top, one jump short from the ground | solo |
| 3 Discovery | redrawn symmetric: shelves on both sides of the pillar; Stella wakes clear of them | parallel |
| 4 Connection | redrawn: wall perches become corner steps plus high ledges — a corner step anyone can reach, a 16 du climb from it only Stella can make | parallel |
| 5 Ascent | redrawn: solid wall blocks, Alex's home on the right one's top, clear sky where Stella lifts him | Alex needs Stella |
| 6 Boost | the fourth ledge gets its box | Alex needs Stella |
| 8 Steps | a relay: a beam with a perch at each end | relay |
| 9 Patience | corner steps; perches a double-line nearer the pillar (a solid stair beside the perch handed Stella the climb alone) | Stella needs Alex |
| 10 The Exit | redrawn symmetric; a relay over a tower | relay |

Unchanged: 2, 7. Six of the eight two-shape levels still need a friend,
in three shapes now: four one-way and two relays.

**Still owed:** a playtest of all of the above, the hardware validation
rc3 already owed, and the stale claims listed in the review that opened
this (the manual's "red doors" tip and its name for the endless game, the
landing page's byte count, Game 2's bank-0 figure, and whether Quest 2's
timer is meant to be forced — the README and #13 say so, the code does
not).

### The reset routine never cleared RAM

Found while giving the tune a counter: `Reset`'s loop (the same one, with
the same comment, in Game 2) pushes 256 zeros **onto the stack page**,
$0100–$01FF. A push cannot reach the console's RAM at $80–$FF, so "clears
TIA + RAM" was never true, and Game 1's "State = STATE_TITLE (0) from the
RAM clear" rested on RAM happening to be zero at power-on. Real hardware
does not promise that. Run with anything else in RAM, the machine drew the
game kernel from random pointers, console RESET changed nothing, and only
fire reached the title. Game 2 already sets `State` outright — presumably
because a cold boot misbehaved there once. Game 1 now clears $80–$FF for
real (7 bytes) and RESET returns everything to zero.

### Running the ROM headlessly

Everything above about input, the tune and the reset was checked by running the
assembled ROM on a small 6502 interpreter rather than by reading the listing, and
it is in the repo: **`tools/headless.py`** (`make headless`). It is a 6502 with the
RIOT timer and the input and audio registers the game uses, driven a frame at a
time; there is no beam, so it cannot see the picture or notice an overrun. What it
does is walk every screen — a cold boot with garbage in RAM, title, story, play,
the tune on its grid, the completion beat, two shapes, the ending, the upside-down
replay, the epilogue, endless, reset — and check what must be true of each; and
with `--compare OTHER.bin OTHER.sym` it feeds two ROMs the same random input and
reports the first frame on which their memory differs, which is how the `FireEdge`
refactor was proved to change nothing (eight runs of 6,000 frames, identical —
state and audio every frame; its memory only on the last frame, as #37 found).

It earned its keep on its first outing: three faults in the new tune code were
invisible in the source and obvious in the trace — a rest written as
`lda #0 / bne`, which is not the unconditional branch it looks like (every rest
played the *highest* note at full volume); a 32-step table indexed by a counter
that could only count to seven; and the tune running after the goal check on the
frame a level completes, so its last note held through the fanfare. It also caught
several bugs in itself before it caught any in the ROM, which is the right order,
and its own first version mislabelled the audio registers and reported each
frame's starting state — both of which showed up as failures of a ROM that was
correct. **A harness that fails is not evidence against the thing it tests until
the harness has been made to fail on purpose**: compare two ROMs that differ and
see it say so.

## 36. The Sky: Scenery Where No Shape Can Go, and Two Levels That Climb

**Question:** Every room kept to the bottom 40% of the screen. Is that a
limit of the engine, or a constraint to make levels easier to check — and
if nothing can ever climb above the middle, what harm is there in drawing
something up there? (The author asked for both: fuller rooms, and one or
two levels that climb.)

**Status:** DECIDED (2026-11-25) — **not a testing constraint, and not a
hard limit.** "Nothing can stand above the middle" was true only of the
levels as drawn: the highest surface any of them offered was du 48, in 8
and 10. Measured on the engine:

- One jump lands a shape 16 du higher — a sixth of the screen — and 24 du
  higher off the other's head.
- Given a staircase, Stella alone climbs to du 16; only the top band is
  dead, because the top of the screen cuts the jump.
- Every platform off the centre line needs its mirror twin, against six
  boxes. The levels were spending theirs on the puzzle at the bottom.

### Scenery above the highest point a body can reach

Anything drawn where no body can ever get is scenery, costs nothing (a
level's drawing is 36 bytes whether used or not), and `check_levels.py`
already allowed it. What it did not do was judge *reach* well: it took the
tallest box as the highest foothold, so a pillar nothing could climb put
its own top — and all the sky above it — off limits in three rooms. It now
starts from the floor and keeps only the tops some shape could land on
from a height it already has, alone or off a friend's head, judged by
height alone (which can only over-estimate). Lower L3's pillar by one band
and the build fails: its sky is no longer out of reach.

The look is a decision, not a rule: **hollow shapes** — windows and arches
hanging from the top edge — because a filled slab floating up there reads
as a platform you cannot reach (tried, and rejected on sight). A different
skyline per room, so a room can be recognised when it is upside down.

Room for sky, in bands of eight du: four in 1, 3 and 6; three in 2, 4, 7
and 9; one in 8; none in 5 and 10.

### Two rooms that climb

- **5 Ascent → du 24.** A floating stair of four *centred* slabs: a
  centred slab is one box, so the stair costs four of six. Each step is
  16 du, one jump for Stella alone; her light is on top. Alex's light is
  on the base slab, 16 du up — he still needs her head — so the room stays
  "Alex needs Stella".
- **10 The Exit → du 32.** A relay. Alex's home is the tower top at du 56,
  two of Stella's heads up; Stella's is the cap above it, 24 du higher
  than the tower, one Alex too high from the tower alone. Seven moves,
  three lifts.

Consequence: those two rooms have no sky — a shape can get into every
band of them. That is right: they are the top of the world.

**The grey, done the same day (#37):** the sky was the same grey as the
world. It is two luma steps dimmer now, which needed the kernel
restructured; that is written up with the audit, along with how the
rewrite was proved to draw the same picture.

### A rule for level art, learned the hard way (continued from #35)

- **Measure reach from what can be stood on, not from the tallest box.**
- **A pillar's top is a foothold if it is one boost away.** 4 and 9's
  pillars reached du 40, exactly one of Alex's-head boosts from their
  du-64 ledges; they reach 32 now, and their tops are out of reach.

## 37. The 4K Game Audited: Two Faults, a Kernel Rewritten for a Dim Sky

**Question:** Close Game 1. Before that, read all of it once, end to end,
and measure what cannot be seen in the source: does every line of every
kernel fit its scanline, does every frame's logic fit its blank.

**Status:** DECIDED and done (2026-11-25). Room after it: **13 bytes**.

### What reading found

- **RESET during a sound left channel 0 sounding** through the title
  and every story screen after it: the title silenced channel 1 and
  nothing ever wrote channel 0 until play began. The title writes it
  now (three bytes), which also covers a console at power-on, where
  the TIA is not promised silent.
- **A SELECT held with the stick and fire down ran past the blank** in
  level 3: 2,843 cycles of logic against the 2,816 the timer allows,
  so those frames began a line late. The reload was followed by the
  whole of the frame's logic on top of it. A reload is now the whole
  of its frame (three bytes): 1,185 cycles.
- **Reported, then withdrawn:** the audit first said the ember title
  was black over its bottom third. It is not; the logo is 112 lines,
  not 56, and the title draws all 192. Kept here because a finding
  that is wrong for an ordinary reason is worth as much as one that is
  right.

### What the A/B found, and reading had not

For one frame at the start of every upside-down level, both shapes were
drawn the right way up: `LoadLevel` seeded the kernel's draw heights
without the flip, and nothing corrected them until the next frame. The
draw-position loop is a routine now (`DrawPos`) and `LoadLevel` ends in
it. It would have been found by no one: one frame in sixty, on a screen
that has just changed.

### Measured, harmless, and left

- **Title and epilogue frames are one scanline long** (263 against 262):
  the loop that leaves the logo, and the one that leaves the digits,
  run to 90 and 84 cycles. It costs bytes to fix and shows nowhere.
- **The blank is 89% full:** 2,507 of 2,816 cycles in the worst of
  36,000 random frames. The overscan's 2,176 cycles are unused. Logic
  that is added later belongs there, not in the blank.
- **The story kernel's text-start line sat at exactly 76 cycles**, the
  only line in the ROM with nothing to spare. It has three now (two
  bytes). The game kernel has three, two at a band edge.

### The dim sky

The sky is two luma steps under the world: `COL_SKY = $06` against
`$0A`, one constant, to be tuned by eye in Stella. `BandColr` holds a
colour per band, in record order, so it reads the same forwards and
backwards, and a band line writes its colour in the hblank that the band
countdown used to spend. The countdown was what had to go:

- **X runs 160 ahead.** It counts 160 to 255 and wraps to 0 on the 96th
  du, which ends the loop without a compare, and its low three bits say
  where a du sits in its band. Everything the kernel compares X against
  is stored 160 high to match (`DrawPos`, `FlipG`); `HIDE_Y` is out of
  range either way.
- **Goal marker 0 is a subroutine**, so the band line, the plain line
  and the prefetch line share it.
- **The budget is 73 cycles** between one WSYNC and the next. Line 2
  uses 70 with everything visible (71 at a band edge), the prefetch
  line 70, a band line 64, a plain line 39. Marker 1 stays on line 2
  and marker 0 on line 1, where they always were.
- The kernel with its table is three bytes smaller than the one it
  replaced.

**How it was proved.** Old ROM against new, the same random input for
36,141 frames: memory and audio identical (pointers, the kernel's own
heights and one scratch byte aside); and scanline by scanline, the same
writes to the three playfield bytes, both shapes and both lamps, in the
same order — except nine frames, which are those upside-down first
frames, where the old ROM was the one drawing wrongly. With RESET pressed
in mid-sound, the only difference is channel 0: silent in the new ROM,
still sounding in the old.

**Not seen yet.** None of this has been looked at in Stella or on a
console. What to look at: the grey (`$08` is one step dim, `$04` is
two), and whether the sky now reads as distance.

### The harness learned to count

`tools/headless.py` counts cycles now: a WSYNC sleeps to the end of its
scanline, and the timer runs through it. Three checks came with that —
the game kernel always reaches its next WSYNC inside the scanline (the
latest write is at cycle 72 of 76), the blank holds every frame's logic
(SELECT held with the stick and fire down, in every level, both ways up,
included), and the band colours come out in the right order both ways
up. Its A/B compares every frame's memory. Until today it compared each
frame's state and audio registers and the **last** frame's memory, so
the `FireEdge` proof in #35 was weaker than it said; it is as stated
now.

## 38. The Manual for Game 1: Drawn Pictures, a Cast, and the Stranger

**Question:** The manual still described RC1: exit markers a shape left
by, a rainbow title, "red doors", and two modes numbered as if they were
the series' games. Its screenshots show rooms that no longer exist. What
should the manual be for the game as it is, and where do its pictures
come from when nobody can take new ones?

**Status:** DECIDED and done (2026-11-25).

- **Both manuals, same content.** `MANUAL.md` is the text the website
  links to; `manual/manual.html` is the illustrated, printable one. They
  say the same things in the same order.
- **Pictures are drawn from the cartridge.** `make pictures`
  (`tools/manual_pictures.py`) turns the level records and the text
  tables into pixels: each room with both shapes where they wake and each
  light in both its places, one room upside down, the title in both
  skies, the five narration screens, the cast to scale, the closing
  screen, a room with the clock low. The geometry is the game's. A room
  cannot change without its picture changing, and no picture can show a
  room that was not shipped. The RC1 screenshots are retired, all ten
  (`manual/SCREENSHOTS-TODO.md` says what to shoot again, for the day
  there is a television in the loop).
- **One story, three characters.** A background for the world as the
  creative brief has it (a constrained world, lights nobody explains,
  the shift, the turning over), a page each for Stella and Alex taken
  from the brief and from what the engine lets them do, and the stranger
  on the closing screen as a teaser: what it looks like, that it
  breathes, that it is not named here. Nothing is said that #15 and #21
  rely on, and its name is left for Game 2.
- **Two modes, not two games.** The story game and the endless game. In
  a four-game series, "Game 1" and "Game 2" on one cartridge read as the
  series' numbers.
- **Everything the cartridge does is written down:** the lights and
  their blinking, standing on a friend, the sky, the two placements of
  the lights, what SELECT does mid-room (the lights may come back in
  their other places, which is what the cartridge does today), the run
  clock and when it runs, the one-minute clock, and every switch,
  including the two that do nothing.

## 39. The Upside-Down Run Gets Its Own Lights

**Status:** Accepted (2026-11-25)

The second run was the first ten rooms with the picture turned over.
Turning the picture changes no puzzle, so ten of the twenty rooms were
already solved by the time they arrived. It was a way to get twenty
rooms out of ten records, and it still is: what changes is the 4 bytes
of each record that held a second set of lights.

- **The second set of lights is the remix.** It used to be a coin flip
  off the frame counter at load, and was mostly a mirror image. Now the
  story game plays it exactly when the world has turned over, and plays
  the first set otherwise. Each remix was chosen by searching every
  standable light position in the room with `check_levels.py`'s joint
  planner and taking the hardest pair that reads as a new idea rather
  than a longer walk. 5 (a leapfrog up the stair, 12 moves) and 7 (a
  relay with a flight across the room, 10 moves) are the big ones; 3, 6
  and 9 are at their room's ceiling already, so theirs are new routes.
- **The endless game keeps the first set.** Its clock falls to 12
  seconds and the remixes run to 12 moves.
- **The endless orientation is no longer the level's parity.** Bit 0 of
  `Rand` chose the orientation and `Rand mod 10` the room. 10 is even,
  so each room always came the same way up. Bit 6 now. Quest is 1 in
  the story and $40 in endless, and LoadLevel's `lsr` reads bit 0 as
  "the story's remix", which is why NextRandom must never use bit 0.
- **8 Patience and 9 Steps change places,** so the first relay is not
  followed by an easier room.
- **SELECT restarts the room as it was.** The manual's "the lights may
  come back in their other places" goes.
- **Cost: none.** 13 bytes free before and after.
- **Not decided here:** whether 7's remix is fun. It needs a person.

## 40. Polish for Game 1: a Glow, the Turn, and ALONE

**Status:** Accepted (2026-11-25)

Game 1 opens the series, so its polish goes into moments that make the
world feel bigger than the room, not into menus or more text. A
two-line narration screen costs about 78 bytes, which is more than
this whole decision spends.

- **Bytes come from code, not content.** `LoadLevel` was open-coded:
  three copies of a 16-bit add for the record pointers, unrolled reads,
  eleven `sta`s of zero. As loops, 13 bytes free became 69, with no
  room cut. The A/B harness proved the new code identical frame by
  frame.
- **The completion glow** replaces the grey strobe with gold that
  fades (luma = StateTimer / 8). The pause is 79 frames so the glow
  starts at luma 8, below the platforms' 10.
- **The turn** holds the first room upright and glowing for 127 frames
  before it loads upside down. It is the completion pause again, with
  Level at $FF so its advance lands on 0: 4 bytes. A rolling animation
  was weighed and left out. The kernel draws bands from Band0 by
  BandStep, and no cheap state in between looks like a turn.
- **ALONE fades** from the title once the stranger has been met, over
  about four seconds, and stays gone until power-off. `AloneFade` is
  the one byte the console RESET switch spares. Its value is 0 at
  power-on (`Reset` loads Y with 0, `Restart` stores Y after clearing
  RAM). The manual keeps it secret: it is the player's to notice.
- **Not done:** a hint of the stranger during play. The closing screen
  carries it, and the game kernel has four cycles to spare.
- **29 bytes free** after all of it.

## 41. The Manual Explains Itself, Behind a Warning

**Status:** Accepted (2026-11-25)

Hoping for an "aha" is a risk: a player who never finds the remixes or
the fading title never gets the payoff. So the manual now says these
things plainly, at the back, behind a warning page that asks the reader
to choose.

- **Behind the Design:** twenty rooms from ten records and the remix,
  the turn, the glow, ALONE fading from the title, the stranger, the
  unreachable sky, the program that solves every room, why the endless
  game keeps the first lights, and the 4,096 bytes. Rooms 5 and 7 are
  pictured upside down with their remix lights (`make pictures`).
- **Walkthrough:** all twenty rooms, written from `check_levels.py
  --joint`'s plans, so every answer is a solution the engine's physics
  accepts. The illustrated manual prints it upside down, with a button
  that turns it over; `MANUAL.md` folds each half into a `<details>`.
- **A correction found on the way:** room 9 (Steps) said Alex must be
  standing home before Stella climbs on him. The planner shows she
  climbs him anywhere on the beam and he walks home afterwards. It now
  says each needs the other.
- The first part of the manual still says nothing about the secrets. A
  tip points to the back for anyone who is stuck.

## 42. Made the 4K Way: the Era Rules for Game 1, in One Place

**Status:** Accepted (2026-11-25). Collects rules decided across #1,
#20, #22, #27 and #31, and says them in the manual.

Game 1 keeps to what a 1977-82 4K cartridge could be. The rules were
decided one at a time; this is the list.

- **4,096 bytes, no bankswitching** (#1, #4). 128 bytes of RAM, 87 used.
- **No on-screen menu** (#22). The options are the console's switches:
  SELECT picks the story game or the endless game, the left difficulty
  switch adds a clock, RESET goes back to the title. Menus grow with
  the series.
- **The story lives in the manual** (#31, #2). The cartridge holds five
  short narration screens; the booklet holds the world.
- **What the hardware draws:** a mirrored playfield (#20), two player
  sprites, a grey world with a few colours, and every screen legible on
  a black-and-white set (#27).
- **Modern tools are in how it was made, never in the cartridge:** the
  level checker, the headless harness and the picture tool run at build
  time and ship nothing (#43).

The manual says this in "About This Cartridge", so a player knows the
limits are chosen, not missed.

## 43. Transparent Use of AI and Tools

**Status:** Accepted (2026-11-25)

The project is developed with generative AI models and with Python
tools written for it. Players and readers should be able to know that,
and nothing in the repository said so.

- **What is said, and where:** the manual's "About This Cartridge" page
  and the repository README both state that the story, characters and
  series are Michael Borck's; that code, level designs, test tools and
  much of the writing are developed with the help of generative AI
  models under his direction; that he reviews, edits and approves all
  of it; and which tools check the game, none of which ships in the
  cartridge.
- **No vendor is named.** More than one model was used over the life of
  the project, and the statement is about how the game was made, not
  whose product helped.
- **Review is stated, not implied.** A name on the cover says who owns
  the work. It does not tell a reader that a person checked what the
  models produced, which is the thing a disclosure is for.
- **Traceability, as far as it goes:** later commits carry a
  `Co-Authored-By` trailer naming the model; earlier AI-assisted work
  is not marked commit by commit, and the README says so rather than
  claim otherwise.
- **Responsibility stays human:** the tools did a great deal of the
  work; the choices, and the responsibility for them, are the author's.
- **The source is linked from the manual,** so the claims can be
  checked: the code, the tools and this decision log are public.
- **Later games** carry the same page, updated for how each was made.

## 44. Two Players in Game 2 — and the Flicker Rule Relaxed

**Status:** DECIDED (2026-11-26) — **Game 2 is playable by one or two
players.** Amends #19 and the "lean into the flicker" change (commit
`82133b8`).

**The idea.** Each player holds one character. DOWN+Fire swaps to
whichever character nobody holds; with three characters and two players
there is always exactly one. One player alone plays exactly as now,
switching among all three. As far as we know the game that inspired the
series is single-player only, so this is a dimension of its own rather
than a borrowing.

**Why Game 2 and not Game 3:**
- The theme. Game 2 is *Stella Was Together*: "not every challenge
  could be overcome alone." It is the first game with more characters
  than one person comfortably steers.
- It is another axis on which each game grows (#22): Game 1 one
  player, Game 2 two.
- It is how the era did it. The console ships with two joysticks, and
  SELECT choosing one or two players is a period game variation, not a
  menu (#22, #42). Game 2's SELECT is unused ("reserved for future
  variation").
- Game 3 is harder: four characters, including Flicker, who flickers
  even while controlled (#29), on two sprites.

**The flicker rule, relaxed.** `82133b8` made the two characters you do
not control always flicker, so that the player learns "the one you
control is solid" and Flicker can break it in Game 3. With two players,
two characters are held and the TIA has two sprites, so the free one
must share a sprite with a held one. The mid-frame P1 hop that #19
built, and `82133b8` left in place but unreachable (`RepoDU` = $FF), is
turned back on: everyone draws solid whenever the free character
separates vertically from a held one, and only when all three stand
level do the free one and one held one flicker. The rule becomes
"everyone held is solid unless all three stand level." One-player mode
may keep the always-flicker look; that is open. We may yet find a
better answer.

**Design consequences:**
- Every floor must stay solvable by one player. The solver proves that
  already; two players acting at once can only make a floor easier,
  which is fine for co-op.
- The player count is chosen on the title with SELECT, shown in the
  game's own visual language (no menu text).

**Prerequisite: RAM.** Two players need a second "who is controlled"
byte, a second fire-button memory and the player count: two or three
bytes, fewer if flags are packed. Game 2 had none to spare: its new
harness found the stack already one byte into the variables (#45). The
hop's own six bytes (`P1Y2`..`P1Nu2`), unused since `82133b8`, become
needed again. RAM has to be reclaimed before two players can be built.

**The cartridge formats, for the record.** The 2600 sees only 4 KB of
cartridge at a time, so every game past the first bank-switches:
Game 2 is 8K as F8 (two 4K banks, already in use, and #9 made banking
the story's world-swap, now delivered by pointer swaps). Game 3 is 16K,
F6, four banks. Game 4 puts an ARM processor on the cartridge, as Champ
Games-style homebrews do: the ARM runs the game and prepares each
line's data, and the 6502 still feeds the TIA every scanline from what
the ARM prepared.

## 45. Game 2 Gets a Harness — and What It Found

**Status:** Accepted (2026-11-26)

Game 1's `tools/headless.py` found faults that reading the source had
not. Game 2 had no equivalent, and two players will touch the kernel
and RAM, so it gets one first: `games/02-stella-was-together/tools/
headless.py`, run by `make headless` (and `make ram` for the RAM
table).

**What it models that Game 1's did not:** F8 banking (either bank at
power-on); the 2600's address decoding, so RAM is one 128-byte block
that the stack shares; frames counted VSYNC to VSYNC across both banks;
the RIOT timer's first count one cycle after it is set; WSYNC sleeps in
the cycle total. Game 1's harness kept the stack in a separate page and
left WSYNC sleeps out of its cycle count; neither affected what it
checked, but run through the new model Game 1's frames come out at
263-265 lines rather than 262. That is worth confirming in Stella.

**Calibration.** With the timer modelled exactly, Game 2's play frames
come out at exactly 262 lines, the figure its own fix in `fecc421` was
checked against.

**Found, in order of harm:**
1. **The stack overruns the variables by one byte.** 121 bytes are
   declared; the deepest call chain (MainLoop -> WakeLogic or DoneLogic
   -> PrepSprites -> FillP1 -> CharColor) needs 8 bytes of stack; 129 >
   128. The eighth byte is `TimeDim` ($F8), the clock's darkening of
   the sky, which gets `$32` (50). `DoneLogic` repaints the sky every
   frame of the completion beat, subtracting `TimeDim`, so **from the
   second frame of every floor's completion beat the whole sky is
   black**: the "breath" is a cut to black for about 1.5 seconds. The
   waking opening clobbers it too, and does not reload the floor, so
   floor 1 begins with `TimeDim` = 50. This is very likely the flashing
   the author remembered.
2. **Screen changes make frames of the wrong length:** completion ->
   narration 50 lines (the kernel is skipped that frame), narration ->
   floor 287-289, title -> waking 276. A wrong-length frame can make a
   television roll for an instant.
3. **Play logic overruns its blank** in about 2% of soak frames (263-265
   lines), at the vertical-blank wait in `MainLoop`.
4. **Title and narration frames are a steady 263 lines:** the title's
   last logo line and the narration's last line before
   `AnnexOverscan` run past their scanline.

`make headless` fails on (1), the one that corrupts memory, and measures
(2)-(4) as WARN until they are fixed. The RAM table (`make ram`) shows
which screens touch each variable; it is where the bytes for (1) and for
two players (#44) will come from.

## 46. Game 2's RAM: Two Bugs Fixed, Five Bytes Found

**Status:** Accepted (2026-11-26). Follows #45; makes room for #44.

**Fixed:**
- **The stack overrun (#45, finding 1).** `CharColor` is inlined into
  `FillP1`, so the deepest chain is three calls (6 bytes), not four
  (8). The completion beat keeps its sky. 7 bytes of bank 0.
- **The untimed sky was four steps dark, always.** Found while fixing
  the first. `LoadFloor` set `TimerSec` only when the clock was armed,
  so untimed floors kept 0, and the dimming read "no seconds left" and
  took its full 4 luma off the sky. Every untimed floor since the clock
  was added (`41a5b4e`) showed a ramp of 0-4 instead of 0-8. `TimerSec`
  is now set to 45 either way; the clock still only counts when armed.

**Four bytes freed, with no change in behaviour:**
- `StateTimer` shares `WakeT`'s byte. The opening and the completion
  beat never run together, and each sets its own before reading it.
- `StoryAfter` is gone: it was "FloorSeq has reached NUM_FLOORS".
- `StoryId` is gone: the narration after floor n is screen n, so the
  annex reads `FloorSeq`. `FloorStoryTbl` (1 to 9) went with it.
- `TimeDim` is gone: it was a pure function of `TimerSec`. `BuildSky`
  works the dim out when it paints (into `SkyDim`, an alias of the
  physics scratch byte `LV`, since the sky is never painted inside
  physics). It is computed inline, not by a call, because a world swap
  reaches `BuildSky` two calls deep and one more would be the overrun
  again. The clock repaints at exactly the seconds where the dim
  changes: 12, 8, 4 and 0.

**Result:** 117 bytes declared, the stack 6 deep at most, **5 bytes
spare**. Two players (#44) need two or three.

**How it was checked:** `make headless` passes, with two new checks:
the stack against the variables, and (clock off) the sky keeps its full
ramp in play and in the completion beat; the old build fails that one
on 1,059 frames. `headless.py --compare` runs two builds on the same
random input and compares every variable by name each frame, so a
changed RAM layout can still be compared. Against the build with only
the two fixes: six runs of about 4,000 frames through every screen,
identical, skipping only the shared byte (`WakeT`/`StateTimer`), the
scratch bytes `LV` and `Temp`, the pointers, and the removed variables.


## 47. Game 2 Plays Two: SELECT, Two Joysticks, the Hop Back

**Status:** Accepted (2026-11-26). Builds #44 on the RAM #46 freed.

**What a player sees.**
- **The title** shows the player count as the cast. Stella stands
  alone on the bottom sky for one player; for two, Alex stands beside
  her. SELECT toggles it, one change per press. No text, no menu.
- **Power-on is one player.** Console RESET keeps the count, as a
  period game variation does.
- **Two players** start with joystick 1 on Stella and joystick 2 on
  Alex. Each moves, jumps and uses portals and rifts with their own
  stick. DOWN+Fire takes the one character nobody holds (0+1+2 = 3, so
  it is 3 minus the two held). Both held characters have wide eyes,
  full colour and a fast-blinking home lamp.
- **One player** is unchanged: DOWN+Fire cycles all three, and the two
  you don't hold always alternate at 30Hz (the rule from `82133b8`).

**Sprites in two-player mode.** #19's partition comes back, for two
players only. Of the three pairs, the first that separates vertically
shares P1 (hopping mid-frame) and the odd one out gets P0. Pairs are
tried so the odd one out is joystick 1's character, then joystick 2's,
then the free one. When no pair separates (all three level), the frame
falls back to the one-player look. In the harness soak, 70% of
two-player play frames draw everyone solid. `tools/picture.py`
renders frames from the ROM's own TIA writes, and shows Stella, Marcus
and Alex all solid in consecutive frames.

**RAM: one byte.** `Active2` is joystick 2's character, `$FF` for one
player, so the player count costs nothing extra. Fire and UP
edge-detection share `FirePrev` and `UpPrev`: bit 7 for joystick 1,
bit 6 for joystick 2. `Pad`, the joystick being read, is an alias of
the hop byte `P1Nu2`, because input finishes before `PrepSprites`
refills it. 118 bytes declared, 4 spare.

**The frame budget moved, and every play frame is now 262 lines.**
Reading two joysticks plus the sprite prep needed about 35 of
vertical blank's 41 lines, while overscan's 23 sat idle. Even one-player
play ran 263-280 lines on a quarter of frames once the input loop went
in. So vertical blank now reads the sticks and preps the sprites, and
overscan, after the kernel, runs physics, the goal check, sound, the
portal and rift blinks and the clock. Each frame still shows input and
physics one step old. The old fault (about 2% of play frames at
263-265 lines) went with it: 0 of 6,400 play frames are off in the
harness, in either mode.

**Cost:** bank 0 is down from 371 free bytes to 70. Act 4 will need
bank 0 room found, or code moved to bank 1 (2.4K free).

**Checked by `make headless`:** one player, joystick 2 never takes a
character and P1 never hops; SELECT toggles once per press and back;
the count survives RESET; two players start on Stella and Alex; each
stick moves only its own character; DOWN+Fire takes the free one, from
either stick; and in a two-player soak the two never hold the same
character. The harness's late-line report now lists only lines inside
the kernel. It used to sweep in vertical-blank WSYNCs from any frame
with a late line.

## 48. Game 2: Every Frame 262 Lines

**Status:** Accepted (2026-11-26). Closes the frame-length faults #45
measured; #47 already fixed play.

**What was wrong, and the fix:**
- **Title and narration ran 263 lines, every frame.** In both, one WSYNC
  landed after its line had ended, which costs a whole extra line. On
  the title it was the first line of the gap under the logo: the
  playfield clear ran before that WSYNC, behind the logo's last line.
  It now runs after it, still before the first visible pixel. In
  narration it was overscan's opening WSYNC: the text's last line plus
  the return and call already reach the next line. Narration now skips
  that WSYNC (`AnnexOverscanNow`); the title, whose last line ends
  early, keeps it.
- **Screen changes ran 276-292 lines.** Leaving the title or a
  narration, bank 0 set up the opening or loaded the floor between
  frames, outside any timer. Two one-frame states now do it inside a
  frame's vertical blank: `STATE_OPEN` (the title's fire) and
  `STATE_LOAD` (the next floor). `Bank0Entry` is now just `MainLoop`.
- **The end-of-floor pause's last frame was 50 lines.** When the pause
  handed over to narration, the frame skipped the kernel. Every bank-0
  frame now draws the game kernel, that one included.
- **The clock running out** reloaded the floor inline. Since #47 that
  happens in overscan, after physics, where both don't fit. It now
  sets `STATE_LOAD` and the next frame reloads.

**Checked:** `make headless` reports no warnings. The frame-length,
late-line and logic-budget checks were warnings while the faults were
known; they are now hard checks, so a regression fails the build. A new
check runs a timed floor's clock to zero and sees it start over through
`STATE_LOAD`. Console RESET frames are still excluded: RESET restarts
the machine mid-frame by design.

**Cost:** none. Bank 0 gained 20 bytes (90 free), because the kernel
choice and `Bank0Entry` got simpler.

## 49. Game 2: One Colour per Character in Play

**Status:** Accepted (2026-11-26). Amends #27's "Active is +2" for play;
#27's palette, luma order, lamps and shape echo are unchanged.

**What was wrong:** #27 gave a held character its bright colour and a
free one its colour two luma steps darker. In one player that step never
reached the screen: the free pair flicker on P1, and flicker tenants were
lifted +2, back onto the bright colour. Two players (#47) exposed it
twice:
- **The free character drew solid in its dim colour.** Dim Marcus ($82)
  all but vanished on the dark home blocks.
- **A held character sharing P1 in a level frame was lifted past its
  colour.** Alex's $CE + 2 = $D0: hue $D at luma 0, a dark wrong colour.
  Stella and Marcus drew $3A and $86, off the series palette.

**Decision:** in play every character draws in its own colour
(`ColBriTbl`), held or free. "This one is free" is carried by the eyes
(the squint, #47) and, in one player, by the flicker. The dim table now
only serves the waking opening, where Marcus is asleep. `CharColor` is
gone and `FillP1` lost its lift.

**Checked:** the harness records every sprite colour write; in play and
in the end-of-floor pause every one must be $38, $CE or $84. The
previous build fails that check with $36, $3A, $82, $86, $CC and $D0.

**Cost:** none; bank 0 gained 34 bytes (124 free).

## 50. Game 2: Floor 9 Proves Its Way Back

**Status:** Accepted (2026-11-26).

**Question:** floors 8 and 9 printed identical solver figures. Is one a
copy of the other?

**Finding:** no. They share their geometry with worlds A and B
exchanged: floor 8 has the stairs in A and the homes in B, floor 9 the
homes in A and the stairs in B. The solver's reach is over both worlds
together, so the figures match. What floor 9 is for — "a door you may
owe two crossings" — the solver never checked: `swapboth` only proves
that neither world alone is enough, which is true of both floors.

**Decision:** the dual-world solver can cap the number of swaps. A new
`return` mode proves that one swap from world A gets at least one
character short of home. Floor 9 is now `swapboth+return`, and every
swap floor prints who needs the return: nobody on floors 7 and 8;
Stella and Marcus on floor 9 (Alex's home is the perch both worlds
share, so one crossing is enough for him).

**Cost:** solver only; the ROM is unchanged.

## 51. Game 2: Room for Act 4 — the Annex Takes Jobs

**Status:** Accepted (2026-11-26). Act 4 is two floors (the seam, then
where they meet), and Game 2 gets endless mode and the run clock. Bank 0
had 124 bytes free, and the floors alone need about 270.

**The constraint:** the picture is drawn from bank 0, and the kernel
reads the floor records directly, so floors must live in bank 0. Bank 1
(the annex) already held the title and narration, but only as whole
frames: bank 0 handed the frame over and took it back.

**Decision:** bank 0 can now call bank 1 mid-frame. The stubs already
had an unused call-and-return pair (GoCopyB, from the world-swap
prototype), so this costs no stub bytes. It is now `GoAnnex`: bank 0
loads Y with a job and calls it; bank 1's `AnnexJob` runs the job, which
ends `jmp GoBackBank0`. The bank switch overwrites A, so a job answers
in X. A job can't call bank-0 routines; bank 0 keeps those calls and
asks the annex again. Moved:
- **The waking opening's phases** (black, sky, eyes, Stella's fall,
  Alex sliding in). They only touch RAM. Bank 0 keeps the calls to
  `LoadFloor`, physics and `PrepSprites`.
- **The sound engine.** It reads RAM and writes the sound registers,
  nothing else, and the second sound voice can now grow in bank 1.
  Its exits jump back instead of returning, so the stack is no deeper.

**Checked:** the A/B harness ran the new ROM against the old for eight
6,000-frame runs of random input: RAM and all six sound registers are
identical frame by frame, except two scratch bytes (`Temp`, `CYH`) that
hold the address of a floor record's plane, which moved down with the
code. A new check plays the opening untouched: all five phases in
order, floor 1 after 294 frames (as before), every frame 262 lines. The
stack is still 6 bytes deep at most.

**Cost:** bank 0 went from 124 to 459 bytes free; bank 1 from about
2,120 to 1,979.

## 52. Game 2: Endless, Its Score, and the Run Clock

**Status:** Accepted (2026-11-26). Game 1's endless game and run clock
come to Game 2, with one addition: the endless score shows floors
survived *and* time survived.

**What a player sees:**
- **SELECT on the title steps through four games:** one player, two
  players, endless with one, endless with two. The figures under the
  title show the player count, as before. The endless games turn the
  title sky ember, which is how Game 1 marks its endless game.
- **The endless game** skips the opening and the narration. Each floor
  is drawn at random from all nine, never the same one twice running.
  The clock starts at 45 seconds and loses two a floor, never going
  under 12 (Game 1's numbers). When it runs out, the run is over.
- **The run clock** counts every second played, timed or not, from
  floor 1 to the end.
- **The score screen** follows the story's last narration, or the end
  of an endless run. It uses Game 1's six-character digits: the story
  shows its time (`  312 `), the endless game its floors and time
  (`14 312`), over black or the ember sky. Fire returns to the title
  after a one-second beat, and the chosen game survives console RESET.

**RAM:** one byte. `Mode` holds the endless flag, the player count and
the floor count (bit 7, bit 6, bits 5-0, the count stopping at 63).
RESET passes it in Y, as it passed `Active2` before. The run clock's
low byte is the opening's phase byte, which is dead once the opening
hands over; that is when the clock is zeroed. The floor clock no longer
needs its own on/off byte: an untimed floor keeps `TimerSec` at `$FF`.
Spare RAM went from 4 bytes to 3. A clock "second" is 64 frames, as the
floor clock's is.

**Found on the way:**
- **Game 1's digit routine has a latent fault.** With VDEL on, P1 shows
  a delayed copy that only a `GRP0` write updates, and the routine
  clears `GRP0` before `GRP1`, so P1 keeps the last row of the sixth
  character. Game 1's sixth character is always blank, so it never
  showed; `14 312` ends on a digit and drew three white stripes down
  the screen. The routine also returns after its line has ended, so
  its next WSYNC lands late. Both are fixed in Game 2's copy, and the
  picture renderer now models VDEL, which is how the stripes showed.
- **The harness rounded frame lengths.** It divided a frame's cycles by
  76 and rounded, so a 262.54-line frame read 263 and a 262.45-line one
  would read 262. It now counts scanline boundaries between VSYNCs,
  which is what the TV sees. That exposed three handovers that really
  were 263 lines: the frame after console RESET (start-up now ends on a
  WSYNC), the last narration into the score (it now jumps there
  directly), and the narration into the next floor. Bank 1 now hands
  frames back past bank 0's check of which bank a state belongs to,
  which is never needed on that path and cost the time it didn't have.
  Every frame writes VSYNC at cycle 38-42 of its line; across a long
  random run the latest any screen change writes it is cycle 65.
- **The opening's last frame** loaded floor 1 as well as running the
  opening's physics, and ran to 263 lines. It now goes through
  `STATE_LOAD`, like every other screen change.
- **The level checker's table-length test** could not tell bank 0's
  labels from bank 1's (both banks sit at `$F000`) and had been
  comparing against both. It now reads which labels the source puts in
  bank 1, including its include files.

**Checked:** a new endless test plays nineteen floors and checks the
clock (45, 43, … 13, 12, 12), the count, that no floor repeats back to
back, that six or more different floors come up, that no narration
appears, that the count stops at 63, and that the run ends on the
score and returns to the title. The walkthrough now ends on the score
and checks the run clock against the frames played. SELECT is checked
through all four games and across RESET. Every frame of all of it is
262 lines.

**Cost:** bank 0 went from 459 to 387 bytes free; bank 1 from about
1,980 to 1,307 (the digit font is aligned so it never crosses a page).

## 53. Character Physics Across the Series: Pass Through, Then Touch

**Question:** Characters can land on each other, but they walk through
each other from the side, and a rider is never carried. Is that right?
What should happen when the one underneath moves, and when does the
series let bodies touch?

**The rule today (Games 1 and 2), now written down:** a friend's head
is a **one-way platform**, exactly like the one-way ledges. You land on
it from above; from below and from the side you pass through. Nobody is
carried: when the one underneath walks away, the rider stays where they
are and drops (#29: "stand on a friend, and if the friend walks away,
you fall").

**Why it stays that way in Games 1 and 2:**
- The solver proves every floor treating friends as surfaces, not
  walls. Solid bodies would make it search all three characters moving
  together, and every proof would have to be redone.
- With two players (#47), solid bodies let one player block another in
  a gap one body wide.
- Game 1 is finished and proved; Game 2's floors are proved.
- The honest objection, recorded: #17 made the world's collision honest
  ("boxes span exactly what they draw"), and characters are honest only
  from above.

**Decision (author, 2026-11-26):** **bodies bump in Game 3**, as the next
step of the awareness arc (#23): Game 1 is blind, in Game 2 they see each
other, in Game 3 they *feel* each other. More memory, more alive.

The condition is that it is **discoverable**, never a silent change.
Pass-through is something players have learned, and #29's amendment
forbids contradicting a learned rule without a channel to announce it.
So Game 3 must teach it wordlessly:
- an early room where a friend stands in the only corridor, so the
  first thing the player does with a friend is walk into them and stop;
- the eyes react to the touch (Game 3's eyes were already planned to
  track and react, #23), so the bump reads as contact, not as a wall;
- a narration line can name the moment after it happens, never before.

**What bumping means, and what it doesn't:**
- **Sideways, bodies block.** To get past a friend you jump on or over
  them, or switch to them and move them. (Pushing a friend along is not
  decided; blocking is the simpler rule and the easier one to prove.)
- **Still no carrying for ordinary friends.** Standing on Stella, Alex
  or Marcus works as it always has. Carrying stays Flicker's gift (#29):
  a stack with Flicker in it fuses into one body.
- **A fused stack meets an overhang as one shape.** It doesn't scrape a
  rider off; it simply doesn't fit, and which characters are in the
  stack, in what order, decides what fits (#29). The expected scrape-off
  rule (a wall stops the rider, the base moves on, the rider drops) only
  matters if a later game adds a carrier that isn't a fusion.

**Consequences for Game 3:**
- The solver must model bodies that block: joint positions where they
  matter. It runs on a PC, so the search can grow; the 16K cartridge
  only has to run the rule. This is real work, accepted.
- Two players can now block each other. Rooms should give a way round,
  or make blocking the point.
- Open for Game 3's design: whether a bumped friend can be pushed, and
  whether two-player mode keeps bodies solid.

## 54. Game 2: Floor 10, "The Seam"

**Status:** Accepted (2026-11-27). Act 4's first floor, made harder
at the designer's request: Alex can only get home on Stella's head.

**The floor.** Every verb meets at the screen's edge. The wrap joins
x=0 to x=160 there, the rift stands there, and in world B a pair of
doors stands beside it (world A has none). All three homes are in
world B: Stella on the seam ledge's right piece (40), Marcus on a
centre ledge (56), Alex on a high ledge (16) he cannot reach alone or
from world B at all. He swaps back to world A on the seam ledge,
climbs Stella onto world A's ledge at 24 (a stepping stone, nobody's
home), climbs her again where that ledge runs through the rift, and
swaps from her head. The floor turns over: he lands home, and Stella
drops from under him onto hers. The solver (`swap+seam+coop+return`)
proves everyone home in world B, nobody home with the doors or the
swap taken away, Stella and Alex not home without the wrap, Alex not
home alone or in one swap, and 52/38/114 ways in. The harness plays
the boost, and the door rules, in the ROM. Narration: "IT WAS / ONE
DOOR."

**Engine.** Doors and rifts share a floor for the first time:
- Doors are true only in world B (ReadPortal checks CurWorld). In B a
  press that misses the doors is left for ReadRift; one that hits a door
  is spent on it (the door wins where they overlap).
- The doors stand in PF0 beside the rift, so world B has its own PF0
  pair after the record (ON +126, OFF +138). BlinkRifts picks it and
  blinks doors and rift together; BlinkPortal leaves rift floors alone.
- `MulNine` became `MulFloors` (stride NUM_FLOORS).

**The solver was wrong twice, and the first layout shown could not be
finished.** It proved each character on its own. But SwapWorld flips
the floor for everyone, and CheckGoal wants all three home at once, so
a floor finishes only in a world where every home is standable; the
first layout had Stella's home only in B and Marcus's only in A.
`survey_dual` now judges every character in one shared finishing
world. And a friend's head was only counted where the friend could
walk without doors or swaps, so no boost on a door-reached ledge could
ever be found; helpers now take their footing from their own two-world
search. Floors 1–9 still prove under both.

**Found on the way: a vertical-blank overrun on floor 5** (two
players, both moving, on its four walls), in the shipped ROM too. The
soak used to jump floors by writing FloorSeq without loading the floor
(it now goes through STATE_LOAD), which hid it and then, on floor 10,
produced a frame no game can reach. Overscan has only 2 ticks to
spare, so the fix is cheaper code: ClampBoxes now visits only the
solid boxes. Every record already lists the ground first, then its
solid boxes, then the one-way ledges, so a 10-byte `FloorSolidN` table
gives the count, and check_levels.py audits the order in both worlds.
Vertical blank now keeps at least 5 ticks spare. The endless test also
finishes floors after a seeded, varying time, so it tests the picker
rather than the harness's fixed rhythm.

**Cost:** bank 0 has 169 bytes free (from 387): the record is 150
bytes, the tables and code the rest.

*Corrected by #55:* with mid-air steering in the solver, Marcus can't
get home alone either. The floor proves with Alex, then Marcus, then
Stella, who comes home last and alone. Its ways in are now 202/46/80.

## 55. Game 2: The Solver Learns to Steer in the Air

**Status:** Accepted (2026-11-27).

**The bug.** ReadInput reads the stick on every frame, in the air too,
so a player can turn round or stop mid-jump. The solver held one
direction from take-off to landing. Anything it called unreachable
might still be reachable by steering, so every "can't" proof was
unsound. A ROM test found one: on a draft of floor 11, Stella stepped
off a ledge, steered back under, and landed on a home the solver said
she could never reach. A second bug pointed the other way. `arc`
worked out Marcus's frame parity once and never flipped it, so in the
air he moved 2 px a frame, not 1.5, and the solver gave him reach he
doesn't have.

**The fix.** `Char1.lands` follows every steering choice (left, none,
right) on every frame of a fall or jump. Bodies at the same height and
speed are grouped, so the search stays tractable. Parity flips every
frame. Walking off a ledge, jumping, landing from a door, and landing
from a swap all go through it. A full `make` now takes about 3 minutes.

**What changed.** Floors 1-9 still prove, with new margins. Floor 10
didn't: it had only one solo finisher, and the coop rule asked for
two. That rule was a stand-in for the real question: can the three
finish in some order? Friends who are already home can't come back out
to boost. `booster_order_dual` asks that question directly. Someone
has to get home using only friends who are still out, and the last
one home has to get there alone. Floor 10 passes: Alex, then Marcus,
then Stella.

**The sky moved to the annex.** BuildSky's body, its two ramps, and
FloorSkyTbl are now bank 1's `JOB_SKY`. Bank 0 keeps a three-byte stub.
That frees 86 bytes for the finale (bank 0: 255 free). Frame timing is
unchanged (vertical blank at least 5 ticks spare, overscan 2).

## 56. Game 2: Floor 11, "Where They Meet"

**Status:** Accepted (2026-11-27). The last floor of the game, and the
hardest. Floor 1's totem comes back upside down, and nobody gets home
the way they got onto the floor.

**The floor.** The totem is three centred ledges in world A, widest
on top: Stella's (24, 48-111), Marcus's (40, 72-87), Alex's (56,
72-87). Nothing reaches them from the floor, even on a friend. The way
up is in world B. Swap at the rift and take the left door, which lets
out on a high walkway (32) that exists only in B. Everyone gathers at
its very edge, where the rift is clear of the door, and one of them
swaps back. All three fall onto world A's seam stone (36), the only
thing under the walkway's end. From there:

1. Stella jumps from Alex's head straight onto the top ledge. Alex
   stands furthest in, since he is 16 px wide.
2. Alex leaps home alone. He is the only one fast enough.
3. Marcus goes last. The top ledge is a lid: it catches anyone who
   jumps high enough to clear it, so it shuts him out from above.
   Alex's head, at the right end of his ledge, is the one step Marcus
   can reach under it. From there he hops up to his own ledge.

Narration: "STELLA WAS / TOGETHER."

**The swap is global, so the order is the puzzle.** The totem exists
only in world A. Once anyone is home, another swap drops them off it.
So every swap has to come before anyone gets home: up through B
together, down onto the stone together. Then nobody is left to boost
the first two to leap, so the order is forced. The solver judges one
character at a time and lets a friend stand anywhere the friend could
ever reach, so it calls other orders possible, including one that
needs Alex in two places at once. A draft of this floor passed the
solver on exactly that, and the ROM showed it couldn't be played. So
the harness (`the_meeting`) plays the real order in the ROM. It
searches for jump timings rather than assuming them, and it checks
that Stella and Marcus can't leap home from the bare stone. The
solver still proves what it can: everyone home in world A; nobody
home without the doors, the swap, or a way back; a finishing order;
and 86/52/102 ways in.

**Getting here.** A centred totem with the homes in world B never made
world A matter. The doors can drop anyone anywhere in B, so A's stones
were never needed. Putting the homes in A and the doors in B forces
everyone across and back. The wrap never shows up as a route of its
own here, though the solver finds it needed (the stone is one stone
across the seam, and a swap at the right edge needs x of 152 or more).
The real-play model that found this layout, with friends fixed in
one place, lives in the session's scratch search, not in the repo.

**Cost:** bank 0 has 80 bytes free (from 255): the record is 150
bytes, the tables the rest.

## 57. Game 2: The Sky Climbs With Them

**Status:** DECIDED (2026-11-27).

The kickoff's "altitude is the progress bar" asked for a sky that
changes as the tower is climbed: dusk violet, deep night, strange hues,
dawn. #27 later took hue away from the world (colour means agency), and
said the sky would *brighten* as you climb instead. This is that sky.

**Four ramps, one per act.** Each act's 12-band sky, zenith first:

| Act | Bands (luma) | Bands 0-10 summed |
|---|---|---|
| 1 (wrap), the title, the waking | 0 0 0 2 2 2 4 4 6 6 8 8 | 34 |
| 2 (portal) | 0 0 2 2 2 4 4 6 6 8 8 8 | 42 |
| 3 (worlds) | 0 0 2 2 4 4 6 6 8 8 8 8 | 48 |
| 4 (finale) | 0 0 2 4 6 6 8 8 8 8 8 8 | 58 |

The grey climbs a little higher up the sky each act. At the summit most
of the sky is light, and the black is a strip overhead.

**What it means (the manual's story).** Game 1's world was grey rooms
with a darker sky you could only look at. Game 2 opens on black
overhead and a little light at the edge of the world. Stella, who has
only known the end of things, takes it for dusk. It isn't. It is the
hour before dawn, and every floor they climb together, the light climbs
too. The game never says how high you are; the sky does. That keeps the
series arc of #27: the world is still grey (colour is for those with a
will), but in Game 2 it has started to change. Draft for the manual:

> **THE SKY**
>
> The tower has a sky, and it is never quite the same twice.
>
> When the three of them set out, it is nearly all dark: black
> overhead, a little grey at the edge of the world. Stella took it for
> the end of a day. She had only ever known the end of things.
>
> It was not dusk. Every time they climb higher together, the grey
> climbs too. By the top of the tower the light has nearly filled the
> sky, and the dark is a thin strip overhead. It had been the hour
> before dawn all along.
>
> Nobody will tell you how high you are. Look up.
>
> In the tower's other truth the sky runs the other way, light above
> and dark at your feet. That is how you know which truth you are
> standing in.

**Why two black bands stay at the zenith in every act.** World B reads
the same ramp backwards (the which-world tell). The ground's box covers
band 11, so band 10 is where everyone's feet are, and in world B it
gets the ramp's second entry. If that is not black, dim Marcus ($82) is
dark blue on dark grey, the "vanishes on dark ground" fault of #49. A
first draft lit the zenith for Act 4 ("no void left") and the render
showed exactly that. The harness now fails the build if world B's
bands 10 and 11 are not black.

**Contrast, band by band** (#27 asks for it). Stella is luma 6/8,
Marcus 2/4, Alex C/E, platforms A. Alex never meets the sky. Higher
acts put more bands at 6-8, so Stella shares luma with more of the
sky: in Act 4, world A, from band 6 down to her feet. Hue still
separates her (orange on neutral), the same residual #27 accepted, and
the render reads clearly. Marcus shares luma 2-4 with fewer bands as
the acts climb. The sky never reaches A, so platforms always read, and
the completion beat's +2 breath tops out at A only on the brightest
bands, as it already did.

**How.** `FloorSkyTbl` (bank 1, beside `SkyJob`) now holds each floor's
act as the index of its ramp's horizon band in `SkyRamps`. `SkyJob`
walks the ramp down from there in world A, or up from its zenith in
world B, so one ramp serves both worlds and `GradOfsR` is gone.
`GradOfs1`, which the title and the waking read, is Act 1's row. In the
endless game a random floor keeps its own act's sky.

**A fault found on the way.** `SwapWorld` called `BuildSky` with
`Temp` still holding its pointer loop's record offset, and `SkyJob`
adds `Temp` to every band as the beat's "breath". So since world B
arrived, world B's sky has been $72-$7A: a blue, not grey, against #27.
It held until the next repaint (the clock's dim, or the completion
beat). Fixed by zeroing `Temp` before the call. The harness never saw
it because its sky check read only the luma nibble; the new check
compares whole bytes, both worlds, every act.

**Checks.** `make headless` reads each act's sky in both worlds from the
ROM's own play and checks: it is the act's ramp, world B is the same
ramp backwards, every byte is grey with luma 0-8, world B's ground
bands are black, and each act is brighter than the one below.
`make picture` writes `sky-act1..4.png` and the world-B pair
`sky-act3-b.png`/`sky-act4-b.png`. `check_levels.py`'s table-overrun
check now measures a bank-1 table against bank-1 symbols; it had been
measuring `FloorSkyTbl` against bank 0's, and passed by luck.

**Cost:** bank 0, 4 bytes (76 free); bank 1, 36 bytes (1,107 free).

## 58. Game 2: Two Voices — the Lament, Held Up

**Status:** DECIDED (2026-11-27), chosen by ear from five rendered
drafts: B for the music, plus D and E.

Game 1 is one voice: the lament (#16, amended). Game 2 had no music at
all. It now has two voices, and the second one is the point.

**B, the music.** Channel 1 plays Game 1's lament, note for note,
at Game 1's speed (a step every 16 frames, twice as fast while the
clock is under 16 seconds). Channel 0 holds a low root under each half
phrase: C minor, Eb, Ab, Bb, and home to Eb. It is Stella's song from
when she was alone, with someone else holding it up. Where Game 1's
lament ended on its lowest note, unresolved, the bass under it now
goes home.

**D, homecoming.** Each character has a note, dark to bright as their
colours are: Marcus Eb, Stella G, Alex Bb, an Eb major chord between
them. Each arrival home sounds its owner's note. The last arrival
plays the homecoming: the three notes in turn, then low Eb under high
Eb on both voices, fading. It replaces Game 1's two-note fanfare,
which #26 had kept as "one sound of completion" for the series. Game
2's completion is three characters, so it gets a chord.

**E, who jumped.** The jump keeps its rising tone, pitched by the
jumper: Alex high, Stella where Game 1 had her, Marcus low. You hear
who moved, which matters most with two players.

**Effects share channel 0.** They take it when they speak (jump, land,
portal, swap, home notes) and give the bass back when they finish:
the 2600's usual way of sharing a voice. The lament on channel 1 is
never cut off.

**Tuning.** A TIA pure tone can't play every note in tune. The notes
used are one family the chip plays equally sharp (Eb, G, Ab, Bb, C,
within about 6 cents of each other in both registers), so the voices
stay in tune with each other whatever the absolute pitch. The bass's
Bb is the exception (about 50 cents off the family); it was in the
draft that was chosen, and stays.

**A finding about Game 1, not acted on.** Game 1's `tune_preview.py`
renders AUDC 12 as a pure tone dividing the audio clock by 2, from a
30.1 kHz clock. The TIA's AUDC 12 divides by 6 ([masswerk][m],
[retroisle][r]), and the audio clock is about 31.4 kHz (two per
scanline, 3,579,545 / 114; [AtariAge][a]). If so, Game 1's lament
sounds an octave and a fifth lower on the console than its previews,
with the same intervals. Confirm in Stella before changing anything.
Game 2 plays its melody on AUDC 4 (divide by 2), which matches what
the drafts sounded like, and its bass on AUDC 12.

[m]: https://masswerk.at/rc2018/04/12.html
[r]: https://retroisle.com/atari/vcs/Technical/Firmware/sound.php
[a]: https://forums.atariage.com/topic/257526-musicsound-programming-question-atari-2600/

**How.** `UpdateSound` (bank 1) runs the lament from a 32-byte
`Lament` table and the bass from an 8-byte `Bass` table, both counted
by `TuneStep`. Arrivals come from the home lamps: PrepSprites' lamp
loop already asks `AtHome` of each character every frame, and now
also rotates the answer into `HomeNow`; the sound job compares it with
last frame's `HomePrev`. Jumps set `SoundId` to 8 + the character, home
notes to $10 + the character. `Bank1Entry` silences both channels, so
the title, narration and score are quiet.

**RAM:** none new. `TuneStep` shares `WakeT` (the completion beat
counts it down to 0, so each floor's tune starts on its first note),
and `HomeNow`/`HomePrev` share the narration's `TextEnd`/`TextTop`,
dead during play.

**Checks.** `make headless` plays floor 1 and reads the TIA writes:
channel 1 plays the lament's notes on a pure tone; channel 0 holds the
bass between effects; each jump starts at its character's pitch; an
arrival sounds its owner's note; the last arrival plays Eb, G, Bb and
then the two-voice chord; the narration is silent.

**Cost:** bank 0, 5 bytes (71 free); bank 1, about 300 bytes (805
free).

## 59. Game 2: The Manual

**Status:** DECIDED (2026-11-27).

Game 2 gets a manual in Game 1's form: `MANUAL.md` (the text, readable
on GitHub) and `manual/manual.html` (the booklet, with a cover, figures
and print styles). Same sections in the same order, so the two read as
a set: the world, the cast, getting started, how a floor works, the
story game, endless, the clock, switches, tips, about this cartridge,
a spoiler warning, Behind the Design, and the walkthrough.

**New sections for this game.** "The Tower's Tricks" (the edges, doors,
two truths: one act each, never taken away), "The Sky" (#57's story:
the hour before dawn), "The Music" (#58, told without music theory),
"Two Players", and under About This Cartridge, "From the First Game"
(Marcus is Game 1's stranger; same sizes and colours to the byte; the
lament, with a voice under it; what changed).

**Made the 8K way.** Game 1's page says it keeps to 1977's rules. Game
2's says it takes the next step the real 2600 took: Atari's first 8K
cartridge was *Asteroids* in 1981, which did not fit in 4K and carried
two banks switched by the F8 scheme this cartridge uses
([Wikipedia](https://en.wikipedia.org/wiki/Asteroids_(video_game)),
[Atari Compendium](https://ataricompendium.com/archives/articles/longevity/longevity.html)).
The room went on what a game of 1981 would spend it on, and the
console, its 128 bytes and its switches are unchanged.

**How it was made.** The same disclosure as Game 1: generative AI
models, no vendor named, and that Michael reviewed, edited and approved
all of it. It names what the build's programs check, now including the
ROM playing floors 10 and 11 move by move and listening to the music.

**The walkthrough, hidden (sort of).** As in Game 1: behind a spoiler
page, printed upside down in the booklet with a "Turn it over" button,
and in `<details>` in the markdown. Floors 1-9 are written from the
floor records and the solver's proofs; floors 10 and 11 are the orders
the harness plays in the ROM.

**Floor 10's Marcus, found while writing it.** The record's comment
said Marcus drops from the seam ledge onto the centre ledge. #55 had
already found that he can't, and the harness never played his part.
Tested in the ROM: from the bare seam ledge no leap lands (he is 50 px
short of the centre with about 46 px of airtime); from Stella's head at
the inner end of her home he lands with room to spare. `the_seam` now
checks both, and the walkthrough gives the real order: Alex swaps from
Stella's head, which drops her home; then Marcus leaps from her head.

**Pictures.** `make pictures` (`tools/manual_pictures.py`) renders 28
real frames through `tools/picture.py`. Two frames are merged for each,
keeping coloured pixels, because the two characters you don't control
take turns on screen; every hue is a character or a lamp (#27), so the
merge can't invent anything. Lamps are caught in their lit phase.

**Not done.** The landing page still lists Game 2 as coming soon, so
the manual isn't linked from it. Game 2's floor names in the source
(one comment still said "His Own Truth" for floor 9) were brought into
line with the manual.

## 60. A 2K Prologue, After the Series

**Status:** OPEN (raised 2026-11-28). Come back to it after Game 3.
Nothing is built and nothing in Games 1 to 4 depends on it.

**Question:** The series starts at 4K. The console's first cartridges in
1977 were 2K, *Combat* among them. Should there be a 2K game before
Game 1?

**The idea.** A prologue, a Game 0, and a bonus to the four games:

- **Stella is alone in it.** Game 1 is called "Stella Was Alone" and has
  Alex in it. A 2K game would be the only one where she is the only
  shape on the screen.
- **One or two rooms.** No narration on the cartridge. The story is in
  the manual, as 1977 cartridges did it.
- **The second room is a trailer** (author, 2026-11-28). A short wordless
  scene that shows what is coming: the other shapes, and a look at the
  later worlds. It gives a player a reason to go on to the series.

**Considerations:**

- The series does not need it. The four games are four chosen steps, and
  the brief maps its four stages onto them. Game 1's story is built on
  "four kilobytes of existence". A prologue must not change that line.
- It is not needed for completeness either. The series already skips
  32K. See the note below.
- It would be the natural free sample: the smallest ROM, the shortest
  play, and it ends by pointing at Game 1.
- 2,048 bytes is small. Game 1's drawing loop, one or two rooms and a
  trailer have to fit, with no text and little or no sound. The trailer
  can reuse the one sprite in the other characters' colours and shapes,
  which costs a few bytes each. Budget it before promising it.
- A cut scene is not a 1977 thing. If the trailer stays, the manual
  should say so, as #42 does for Game 1's limits.
- Whatever the trailer shows of Games 3 and 4 has to match what they
  ship. Game 3's closing image, static that falls, is the candidate
  (see `games/03-stellas-journey/DESIGN-KICKOFF.md`). So the prologue is
  built last, when those images are fixed.

**Note: why the series skips sizes.** A bigger ROM adds room and does
not add power. The processor, the 128 bytes of RAM and the TIA's two
sprites are the same at 2K and at 32K, and the program still has to
keep up with the beam on every line. More ROM buys more rooms, more
text, and more drawing loops, each written for one kind of screen. It
also buys tables that trade bytes for time. 16K cartridges were fewer
than 8K, and 32K fewer again. What changed the machine was hardware on
the cartridge: extra RAM on the Superchip, the custom chip in
*Pitfall II* (1984), and today an ARM processor. So Game 3's new things,
the fourth character and the tall rooms, come from design and not from
its 16K, and a 32K game would be Game 3 with more rooms. Even with an
ARM the picture still goes through the TIA a line at a time.

## 61. Game 3, Prototype 1: the Tall Room

**Status:** DONE (2026-11-28). The first of the four prototypes in
`games/03-stellas-journey/DESIGN-KICKOFF.md`, the one the kickoff
called the riskiest. A test ROM, not the game:
`games/03-stellas-journey/src/proto1.asm`, built and checked by `make`
in that folder.

**Question.** Can one drawing loop scroll a room taller than the screen
and draw four characters with the TIA's two sprites, inside 262 lines?

**Answer: yes, with little room to spare.**

**What it is.** One room 32 bands tall, 256 du, two and two-thirds
screens, called "the climb": rungs 16 du apart, a solid block, four
homes near the top. Stella, Alex, Marcus and Flicker in it. The view
moves a du at a time and follows the held character, with a dead zone
of 12 du, at up to 3 du a frame, the fastest fall. On entry it holds on
the homes for a second and a half, then pans down to the cast at 2 du a
frame. Fire cuts the hold short. 16K, F6, all of it in bank 0.

**How four go on two sprites.**

- P0 is the held character, drawn on every frame (#19). When the held
  character is Flicker, P0 draws it on even frames only and lends the
  odd ones to whoever has waited longest (#29).
- P1 draws up to three of the others in one frame. It moves between
  them on the way down the screen, so they must be apart vertically.
  A move takes two du, starts one du after the upper one ends, and is
  nudged off the two lines of each band that the kernel spends on the
  playfield. Two characters about four du apart or more can share P1.
- Characters that overlap vertically take turns. Each frame the one
  that has waited longest is placed first. With all four level on the
  floor, the worst wait measured is two frames.
- Flicker is drawn only on even frames, whoever holds it. Its blink is
  the hardware's arithmetic, as #29 planned.
- A character out of view needs no sprite. A tall room frees sprites
  as well as costing them.
- Pictures are a pointer per character to a table of rows, so a face
  can change by changing the pointer. #23's eyes will want this.

**What it costs.**

| | Used | Spare |
| --- | --- | --- |
| Vertical blank, worst frame | about 40 lines | 2.5 lines |
| Overscan, worst frame | about 19 lines | 3.4 lines |
| Latest drawn line | cycle 71 | 4 cycles |
| RAM | 117 of 128 bytes, the stack 6 more | 5 bytes |
| ROM, bank 0 | 2,710 bytes | 1,376; banks 1-3 empty |

Working out who P1 draws costs most of vertical blank. Overscan is the
stick and physics. Four characters' landings stay cheap because a box
is looked at only if its top lies in the bands the feet passed
through: a table of where each band's boxes start, made with the room.

**Found on the way.**

1. The hop drew its tenant 6 px left. Vertical blank positions with
   indexed stores, which take a cycle longer each, and the hop's
   copy used plain ones. Copying vertical blank's routine exactly was
   no good either: for x 150 it writes RESP1 on cycle 74, and the
   hop's next WSYNC would land a line late. The hop now looks its
   position up in a 160-byte table made at assembly time and writes
   RESP1 by cycle 71.
2. P0 put every character right of x 128 at x 0: a `bpl` meant as
   "always". The picture check caught both of these.
3. Hopping right at a tenant's last row cut that row's second line.
   The hop starts one du later.
4. A home's lamp is its band's colour, and the colour changes at
   pixel 46 on the band's first line. So side walls drawn in a lamp
   band light up with the lamp, and anything left of pixel 48 starts a
   line late in the old colour. The room draws no side walls (x is
   clamped, as Game 2 does), and `tools/genroom.py` fails a room that
   draws left of pixel 48 in a home's band or the band below it.
   Game 2 kept to this by hand.
5. Gopher2600 shows a short black dash at the left edge on each hop's
   line. It is the TIA's HMOVE comb. The picture tool doesn't model
   it, and it is left alone.

**How it is checked.** `tools/check_proto1.py`, 18 checks, about 20
seconds. Every frame is 262 lines and no drawn line runs late, over a
3,000-frame soak of random input with characters dropped on random
ledges. The stack stays clear. The view stays in the room and comes
back to the held character. A frame is replayed from the TIA writes
(`tools/picture.py`). Each character is then either drawn exactly,
row for row and pixel for pixel, or not at all. The only pixels
allowed missing are those P0 covers, since the TIA draws P0 over P1.
Flicker never shows on an odd frame. The held character shows on
every frame it is in view. Scenes: power-on in each of the four
banks, the opening, all four level, all four on different ledges
(P1 hops twice), a character poking in at the top. Three frames
were also rendered in Gopher2600 and agree with the picture tool.

`tools/genroom.py` makes the room from one list of boxes, so what is
drawn and what is solid can't differ (#35). It also writes the homes
and spawns, reading heights and widths from the assembly source.

**What this means for the game.**

- **RAM decides what comes next.** Five bytes are spare. Carrying,
  phasing, switches, gates and the corruption all need state. The
  kickoff kept the Superchip in reserve. It is now likely, and should
  be confirmed before prototype 2.
- **Vertical blank is nearly full.** Work that doesn't depend on this
  frame's view should move to overscan or into tables.
- **Level design buys sprite time.** Characters on different ledges
  are all drawn every frame. Characters at the same height take
  turns. Tall rooms help, since characters spread out.

**Not in this prototype:** markers at the edge of the view for
characters out of it, two players, carrying, phasing, bodies that
block, corruption, gates, sound.

## 62. Game 3 Uses the Superchip

**Status:** DECIDED (2026-11-28, the author). Game 3 is a 16K F6
cartridge with the Superchip: F6SC.

**Question.** Prototype 1 (#61) left 5 bytes of RAM. Carrying,
phasing, switches, gates and the corruption all need state. The
kickoff kept the Superchip in reserve. Is it time, and does it fit the
series?

**What it is.** A RAM chip on the cartridge, also called SARA, with
128 bytes. It sits in the first 256 bytes of the cartridge's window:
a byte is written at $F000-$F07F and read back at $F080-$F0FF. Atari
used it in its own later cartridges; Dig Dug and Galaxian are two of
them.

**Why it fits the arc.** Every game runs on the same console, and
each one moves something new onto the cartridge:

| Game | Cartridge | What the cartridge adds |
| --- | --- | --- |
| 1 | 4K | the program |
| 2 | 8K, F8 | more program than the console can see at once (bank switching) |
| 3 | 16K, F6, Superchip | memory of its own |
| 4 | ARM | a processor of its own |

The console never changes. More of the machine moves onto the
cartridge each time. That is the landing page's "the intelligence
lives in the cart", told one step at a time. Each step is a real
kind of cartridge, built in the order the industry built them.

**What it costs.**

- The first 256 bytes of every bank are the RAM's window, so 1K of the
  16K holds no code. Code starts at $F100 in every bank.
- A byte is written at one address and read at another. An `inc` or
  `dec` on it does not work: those read and write the same address.
  A value that counts goes in zero page, or takes a load, an add and
  a store.
- Reading the write half writes whatever is on the bus to it. Nothing
  may read there. The harness counts any read and fails it.
- Reads cost the same as any ROM read. The kernel's indexed loads
  through a pointer don't care which they read.

**What changed in prototype 1.** The home lamps (13 bytes, read by the
kernel on every band) moved to the Superchip, as the first test of it
in the hottest path. Zero page now holds 104 bytes and the Superchip
13, so 24 bytes of zero page and 115 of cartridge RAM are free. The
ROM is laid out so every bank's first 128 bytes repeat as its next
128, which is how emulators tell a Superchip cartridge. Stella's
`-rominfo` reports it as F6SC. Gopher2600 draws the lamps from it,
and its frames match the build before the move. The harness models
the chip, and `make` checks all of this: 22 checks.

**Still to do.** Run it on a flash cartridge on a real console before
anything ships. The Harmony and similar carts should support F6SC.
That needs confirming, not assuming.

## 63. Game 3, Prototype 2: Through the Static

**Status:** DONE (2026-11-28). Its design rules were confirmed by the
author the same day. The frame budget it left unsolved is settled in
#64. The second prototype in
`games/03-stellas-journey/DESIGN-KICKOFF.md`:
`games/03-stellas-journey/src/proto2.asm`, built and checked by `make`
in that folder.

**Question.** Can Flicker carry a stack through the corruption, and
what does it cost?

**Answer: yes. The mechanics work and are checked. The cost used up
the frame: overscan and vertical blank each have 2-4 lines to spare
in normal play, and none in the rarest frames.**

**What it is.** Prototype 1's tall room with band 14 turned to
corruption from wall to wall: below it the lower climb, above it the
homes. Nobody gets up except through it.

- **The static.** A band in gold ($1C, luma C), the first colour that
  is nobody's (#27), at a brightness no character has, so Flicker shows
  inside it. The room's playfield comes in four versions that differ
  only in the static's band, each with exactly half its columns lit, so
  its brightness never changes while the pattern does. The view picks
  another version every fourth frame, never the same twice running:
  15 changes a second. That costs no RAM and no kernel time, only 384
  bytes of ROM, made by `tools/genroom.py`.
- **Touching it** sends a character back to its last lamp: its home if
  it has stood on it, otherwise where it started.
- **Flicker passes through,** and so does anyone in a stack with
  Flicker in it, whether they stand on Flicker or Flicker stands on
  them (#29).
- **A stack with Flicker in it is one body.** Whoever is held walks it,
  at its base's pace, as far as every member can go. Fire jumps the
  whole stack from its base. The one exception is the top member, which
  jumps off alone.
- **A stack without Flicker is as before.** A friend who walks away
  leaves you in the air, and you fall.

**Design rules made while building it.** The author confirmed 1, 2,
3 and 5 on 2026-11-28; 4 is a detail of how the frame's time is
spent.

1. **Only the top leaves.** Fire from the middle of a stack jumps the
   whole stack. Letting the middle jump out split a tower into three
   bodies at once, and three falls in one frame did not fit. It also
   reads as one body, which #29 asks for.
2. **Nobody jumps off in mid-air.** A rider stands only when the stack
   stands, so a rising or falling stack carries everyone through. This
   is Games 1 and 2's rule, since nobody there jumps in mid-air either.
3. **Off the stack inside the static, you go back.** On the rung under
   the static, a rider's head is already in it, and that's harmless.
   Jumping off there sends the rider back at once, before the jump can
   carry them clear. This is the ending's rule in miniature.
4. **Jumping off replaces that frame's walk.**
5. **The static changes 15 times a second.** It is a moving texture of
   constant brightness, not a flash, but it is the largest moving area
   in the series so far. It should be watched by someone sensitive to
   flicker before it ships.

**What it costs.**

| | Prototype 1 | Prototype 2 |
| --- | --- | --- |
| Vertical blank, worst | 2.5 lines spare | 2.5 lines spare |
| Overscan, worst in normal play | 3.4 lines spare | 4.2 lines spare |
| Overscan, worst with stacks | | 0.8 lines spare (default soak) |
| Zero page | 104 of 128 | 117 of 128 |
| Superchip | 13 of 128 | 44 of 128 |
| Bank 0 ROM free | 1,120 bytes | 96 bytes |

Overscan only fits because of a run of savings, each found by
measuring the worst frames:

- Physics skips anyone standing still on a box.
- The stack walk tests only the gap to the nearest edge, not the full
  wall test for every member.
- The search for Flicker's stack runs only when a footing change
  touches it.
- The lamp table covers the whole room in the Superchip and is written
  once, so a frame rewrites four bands, not 13.
- The home test runs for one character a frame.
- The head test is inline.
- Two timer ticks moved from vertical blank to overscan.

**Found on the way.**

1. **A timed loop crossed a page.** Code added elsewhere pushed
   `SetHorizPos`'s divide loop over a page boundary. A branch that
   crosses a page takes a cycle more each time round, so P0 drew 9 px
   right. The picture check caught it. The assembly now fails if that
   loop, or the hop's delay loop, ever crosses a page.
2. **VSYNC started mid-line.** Moving a timer tick then gave frames of
   261 and 263 lines. The frame now starts with a WSYNC. The overscan
   timer is 28, not 29, because at 29 its wait ended so near a line's
   end that some frames ran 263.
3. **The wrong register.** A spawn's x was stored from the register
   holding its y, so the static sent Marcus to x 226.
4. **A hang from the harness.** Placing characters by hand made two of
   them each recorded as standing on the other, and the stack search
   never ended. Play can't do that, but the search now stops after four
   steps anyway.
5. **The kernel's colour store moved into horizontal blank.** The band
   before a new one now ends in a line that fetches, then a line that
   stores. Prototype 1's rule, nothing drawn left of pixel 48 under a
   lamp, is gone.

**How it is checked.** Prototype 1's 22 checks run on this ROM too:
timing, the stack, the view, and pixel-exact pictures. On top of them,
`tools/check_proto2.py` runs 26 checks. Scenes cover the static's
colour, density and movement; being sent back; Flicker passing;
riding; any member driving; Flicker on top; jumping off; no carry
without Flicker. A soak of 2,400 frames keeps building random stacks
with Flicker in them under random input. Gopher2600 renders the
static as the picture tool does.

**What was not solved here (settled in #64).** Longer soaks found rarer frames. On one seed in
five, 3 frames in 8,000 ran 263-265 lines. Each had three or four
characters falling at once while Flicker's stack changed shape.
Physics costs about 4 lines a falling character, and the frame's
logic time is spent. The likely fixes are bigger than tuning:

- a slightly shorter play area, where 92 du instead of 96 frees 8
  lines a frame;
- physics for characters nobody holds, run on alternate frames when
  more than two are falling;
- moving work into the other banks' time, which needs no RAM.

Prototype 3, bodies that block, adds physics, so this has to be
settled first.

**ROM.** Bank 0 is full. Prototype 3 starts by moving the rooms and
the pictures into bank 1.

## 64. Game 3: Nobody Held Moves Every Other Frame; the Screen Keeps Its Height

**Status:** DECIDED (2026-11-28, the author), built into prototype 2.

**Question.** Prototype 2 (#63) left rare frames over 262 lines. Three
or four characters were falling at once, each costing about 4 lines
of physics. Two fixes were on the table: a shorter play area (92 du
instead of 96, which frees 8 scanlines a frame) or physics at half
rate for characters nobody holds.

**Decision.** Half rate. The screen keeps its 96 du, 192 scanlines.
The author's reasons: the screen is already small, Games 1 and 2 use
all of it, and losing a strip 8 scanlines high would change how the
game feels. Game 3 has at most two players, so at most two
characters are held; four players wait for Game 4 (#62).

**The rule.** Full rate, every frame, for:

- the held character (two, with two players);
- everyone in Flicker's stack, which the player drives.

Everyone else is updated every other frame: characters 0 and 2 on
one frame, 1 and 3 on the next. Each update moves them two frames'
worth: gravity twice, then one collision sweep over the whole
distance.

**Why it changes nothing a player can solve.** A character nobody
holds takes no input, so it can only fall or finish a jump already
in the air. Its x doesn't change, and the sweep catches every box top
and head between where it was and where it is. It lands on the same
ledge at the same height; only the frame it lands on can differ by
one. Characters nobody holds already share P1 and are often drawn
every other frame, so moving at that rate doesn't show. The static
still catches them: they move 6 du an update at most, and the static's
band plus the shortest body is 11 du.

A character whose turn is skipped stays marked as moving until its
turn comes. Otherwise physics took one just put down on a friend's
head for one standing still on a box, and it never landed.

**Two more savings that made it fit.**

- **The overscan timer starts first,** before the six stores that
  clear the TIA. Started earlier, it can run 29 ticks (24.4 lines)
  instead of 28, and its wait still ends mid-line, at cycle 36-41. A
  wait ending near the end of a line gave frames of 263.
- **Joining Flicker's stack needs no search.** Someone landing on a
  member joins it, with anyone standing on them, and the stack's
  bottom is unchanged. The full search runs only when a member's own
  footing changes.

**How it is checked.** Every check of #61 and #63 passes: 22 on each
ROM, 26 mechanics checks. The stack soak was also run on ten seeds,
8,000 frames each: 80,000 frames of random stacks under random input,
every one 262 lines. Overscan's worst spare is 0-3 timer ticks;
vertical blank's is 2-4.

**What it leaves.** The frame is full. Prototype 3, bodies that
block, will need time found first. The biggest consumer is P1's
planning in vertical blank, up to 36 lines. Caching the plan between
frames, or a cheaper rule for whose turn it is, is the place to look.

## 65. Game 3's Design, as Settled at the Kickoff

**Status:** DECIDED (2026-11-28, the author). Written up in full in
`games/03-stellas-journey/DESIGN-KICKOFF.md`. Recorded here now that
prototypes 1 and 2 (#61, #63) have tried the parts that touch the
engine.

**Question.** The creative brief, #18 and #34 describe Game 3
differently. Which version does the game build?

**Decision.**

- **The three get no new abilities.** The brief gave Stella a wall
  cling, Alex a slide and Marcus a boost. Stella already jumps the
  highest, Alex already goes under what stops the others, and any head
  has been a step up since Game 1. Flicker is the new ability. This
  keeps #29's rule that a new game adds to what the player knows and
  never makes it false.
- **New moves come from Flicker and from touch.** Ride and phase
  (#29), block (#53) and hold a switch (#34). Nothing is picked up or
  unlocked. Each move is taught by a room that can't be passed
  without it.
- **The corruption is the unstable barrier.** One substance is both
  the hazard and what Flicker phases through. A solid character who
  touches it goes back to the last lamp they reached, and only that
  character. Touching it on purpose as a shortcut is allowed, and the
  solver treats it as a move.
- **Rooms are tall, the world is wide.** A room is two or three
  screens high and scrolls up and down. Rooms join sideways through
  gates, with no sideways scroll. This amends #18 and #34.
- **Two players share one view.** The view holds both held characters.
  DOWN+Fire takes the next free character in view, or lets go. In a
  fused stack, the lowest held member drives.
- **Rooms from Games 1 and 2 come back, larger,** as one screen of a
  taller room.
- **Flicker is the hero, and the player performs the ending.** The
  last gate stays open only while Flicker holds its switch, and the
  player walks the other three out.
- **Paddles and four players wait for Game 4.** Game 3 is one or two
  joysticks.

**What it changed.** The creative brief's Game 3 beat 1 and its
"Enhanced abilities" line, the Game 3 README's first paragraph and its
key mechanics, and notes on #18 and #34. The four parallel bank states
the README listed are not part of the game. #9 kept bank states to
showcase levels, and how Game 3 uses its four banks is still open.

**Still open,** from the kickoff: whether a player can hold nobody and
enjoy it, the number of rooms, whether Flicker thins as the game goes
on, pushing, the form of home (#31), and how the four banks are used.

## 66. Game 3, Prototype 3: Bodies That Block

**Status:** DONE (2026-11-28), the ROM half. The third prototype in
`games/03-stellas-journey/DESIGN-KICKOFF.md`:
`games/03-stellas-journey/src/proto3.asm`, built and checked by `make`
in that folder. The solver that proves a room using blocking is the
other half, and is next.

**Question.** Can bodies be solid sideways (#53) in the same frame as
everything prototype 2 does?

**Answer: yes, after moving the rules to their own bank and finding
six timer ticks for overscan. The frame is full again: at worst one
or two ticks spare on each side.**

**What it is.** Prototype 2's room and rules, plus:

- **Walking into a friend stops you at their edge,** from either side
  and at any speed. The friend doesn't move: nobody pushes, as the
  kickoff recommended.
- **A stack with Flicker in it stops as one** when any member reaches
  a friend outside it. Its own members never block it.
- **Sideways only.** Standing on a head, and jumping up past a friend
  to land on their head, work as in Games 1 and 2. Bodies are not
  ceilings: that would make a rule the player learned false.
- **Two who overlap can walk apart,** and through each other until
  they no longer overlap. Only a jump up past someone, or being sent
  back to a lamp someone stands on, makes an overlap.
- **You land only on a friend who is standing.** A friend in the air
  may still move this frame, so a landing on them would land on where
  they were. You land on them once they have landed.
- **A stack's jump replaces that frame's walk,** as a jump off already
  did (#63, rule 4). One frame of one or two pixels at take-off.

**Where the time came from.**

- **The rules moved to bank 1.** Bank 0 draws. Overscan calls bank 1
  through six bytes at $FFE0 in both banks: a `bit` that switches, a
  `jmp` to the jobs, and a `jmp` back to a `bit` that switches back.
  A `jmp` each way, not a `jsr`, because the stack had no two bytes to
  spare. Bank 0 went from 96 bytes free to 1,610, and bank 1 has
  1,898. The room's tables are split between them by
  `tools/genroom.py --split`.
- **VSYNC's three lines do work.** They were spent waiting. Now a
  TIM8T timer ends them, so their length never depends on the work,
  and inside them the static takes its next version and the room's
  tables are offset to the view. The three playfield tables are 128
  bytes apart, so one sum gives all three pointers.
- **The view moves at the end of vertical blank,** after the frame is
  planned. A frame is drawn where the view was when the frame began,
  so the view follows one frame later. Nobody can see that.
- **The lamps are redone one a frame,** each every fourth frame. Their
  blinks change on multiples of 16 frames, so each lamp's lag is the
  same every time and the blink stays even.
- **Six ticks moved from vertical blank to overscan:** 42 and 35,
  from 48 and 29. Both waits end mid-line, at cycles 28 and 36. The
  picture sits about five lines higher, closer to NTSC's 37 lines of
  vertical blank and 30 of overscan.

**What made blocking cheap enough.**

- The test is sideways first. A step is two pixels at most, so nearly
  every friend is ruled out by one subtraction.
- A stack is tested as one height first, from its bottom's feet up by
  the sum of its members' heights (a 16-byte table). A friend above or
  below all of it costs one test. A stack of all four skips the test:
  nobody is outside it.
- Physics now skips a rider standing on a friend who is standing
  still, as it already skipped anyone standing still on a box.
- A stack's jump no longer walks it in the same frame. A walk and a
  jump together were its heaviest frames.

**What it found.**

- **A landing bug from #64.** When a falling character's feet passed
  both a friend's head and a box top in one update, the box always
  won, even when the head was higher. At one frame's fall (3 du) that
  could not happen in this room. At #64's two frames' worth (6 du) it
  can: Marcus fell through Alex's head and landed inside him on the
  floor. Now the highest surface wins.
- **Three ways a stack came out of line,** found by a new check that
  everyone in Flicker's stack sits exactly on the one below. Physics
  runs one character at a time, so a landing could use where someone
  was a moment before they moved:
  - Flicker landed on Stella's head as she jumped. Now nobody lands on
    a friend in the air.
  - Alex landed on Stella's head in the frame the stack he carried
    jumped. Anyone who lands on a stack's member now joins it at once
    and moves with it.
  - A stack's bottom that landed on a friend was moved twice, once by
    physics and once as if carried. The bottom is now never carried.
- **Prototype 2 keeps all of these bugs.** Its bank 0 has no room for
  the fixes, and it stays as the record of what it was. Its soak skips
  the alignment check, which `make` says.
- **The harness's timers.** It took TIM1T for an 8-cycle timer and
  TIM8T for a 16-cycle one. Nothing used either until VSYNC's timer.
  Fixed in Game 3's `tools/vcs.py`. Games 1 and 2 use only TIM64T, so
  their copies give the right answers and are left alone.
- **Three faults in the harness's own play.** It placed characters
  past the walls, where no walk can go. It judged a picture by who
  was held after the frame, when a handover happens after the
  picture. And it jumped a stack it had just placed by hand before
  the game had found it. Each made failures the game can't have.

**How it is checked.** `make` runs prototype 1's 22 checks and
prototype 2's 26 on this ROM, and its own 19: walking into a friend
from either side and at Alex's speed, Flicker solid too, walking out
of an overlap, walking off a head, jumping up past a friend onto
their head, stacks stopping as one, a stack of all four walking, and
a soak of crowds. The crowd soak puts all four on the floor, walks,
jumps and changes who is held at random, and fails if any walk ever
takes one character into another. Both soaks fail if anyone in
Flicker's stack is not exactly on the one below.

Both soaks were also run on ten seeds of 8,000 frames each: 160,000
frames, every one 262 lines, with no walk into anyone and every stack
in line.

| | Prototype 2 | Prototype 3 |
| --- | --- | --- |
| VSYNC, worst | (waits) | 2 of 23 ticks of 8 spare |
| Vertical blank, worst | 2-4 ticks spare | 1-3 ticks spare |
| Overscan, worst with stacks | 0-3 ticks spare | -1 to 3 ticks spare |
| Bank 0 ROM free | 96 bytes | 1,610 bytes |
| Bank 1 ROM free | 4K, empty | 1,898 bytes |

(An overscan margin of -1 means the timer had just run out when the
wait began. The wait ends mid-line, so the frame is still 262 lines.)

**What it leaves.** The frame is full again. Prototype 4 adds gates
and switches, which are cheap per frame, but the next real cost will
need time found first. The places to look: who P1 draws next is
picked by a search over all four characters up to five times a
frame, and a sorted order made once would do; and a stack's walk
tests each member against the walls and the solids separately.

Gopher2600 runs it at 262 lines and draws the same picture as
prototype 2, four lines higher. Stella reports F6SC.

*Note, 2026-11-29: the same picture, and in both every character is 3
pixels right of its body. Decision #67 found it.*

## 67. Game 3, Prototype 4: A Gate and a Switch

**Status:** DONE (2026-11-29). The fourth and last prototype in
`games/03-stellas-journey/DESIGN-KICKOFF.md`:
`games/03-stellas-journey/src/proto4.asm`, built and checked by `make`
in that folder.

**Question.** Can rooms join by a gate (#65), with a switch that holds
it open (#34), and everything kept as it was left, in a frame that
prototype 3 had already filled?

**Answer: yes. A gate costs the drawing two stores a band, a switch
is checked one character a frame, and changing room takes one frame's
overscan, in place of that frame's physics.**

**What it is.** Prototype 3's rules and room, and:

- **A second room,** "beyond". Room 0's right edge at the floor is a
  gate to room 1's left edge. Room 1 has no static, and its ledges
  have a gap in the middle, so it reads as another place by its shape
  (#34 gives rooms geometry, not colour).
- **The gate** is a thin grey column in the edge's four pixels, which
  no character reaches: Game 2's door, as the kickoff recommended.
  Shut, it is steady and the edge is the wall it always was. Open, it
  blinks. Walking into it takes the walker to the other room's far
  edge, or the whole of Flicker's stack if the walker is in it, in its
  shape. It is three bands high, so a stack of all four fits. A ledge
  above it is still walled.
- **Switches.** A switch is a ledge, lit in the colour of whoever
  stands on it, dark when nobody does. Either room's switch holds the
  gate open. Room 0's answers to anyone. Room 1's answers only to
  Flicker, and is dark in Flicker's hue to say so.
- **Everyone left behind stays where they were.** They are not drawn
  and nothing moves them. When their room is back, they are exactly
  where they were. A friend left on a switch keeps the gate open from
  the other room. Someone left standing on a friend who went falls
  when their room comes back.
- **Down and fire takes the next character wherever it is,** as in
  Game 2 (#47), and the view goes to its room. Taking only the
  characters in view, as the kickoff's two-player rule says, left one
  player no way to bring two friends into the same room: each could
  only follow the last alone. The two-player rule is still to try.

**How it is cheap.**

- **The gate is the ball,** the one TIA object nothing used. Its
  enable is bit 1 of PF0, which the TIA ignores, so `tools/genroom.py`
  marks the gate's bands in the playfield table and the kernel stores
  PF0 again into ENABL, masked by whether the gate shows this frame.
  The band's first line now has six stores. Two values loaded before
  the line starts fit them all before the pixels they change.
- **Someone in the other room waits at x 200,** off the right edge.
  Every test in this room is a test of x against something inside it,
  so none reaches them, and prototype 3's rules run unchanged. They
  stand, so physics skips them. Only the drawing and the hand-over
  look at who is here.
- **A room's tables are one page-aligned block,** so one page number
  finds its playfield and sky. Its BandStart and solids are copied into
  the Superchip when it is entered, and physics reads them as fast as
  before. RoomPtrs got faster: VSYNC has 4 ticks spare where it had 2.
- **The switch is checked one character a frame,** with the lamps, so
  it is four frames late at most.
- **Changing room skips that frame's physics.** It sets the room up
  instead: the switch's and homes' bands back to grey, the static's
  band, the solids, and the ball moved to the new edge. A tower of
  three on Flicker walking through leaves 4 timer ticks of overscan.

**What it found.**

- **Every character was drawn 3 pixels right of its body,** in all
  three earlier prototypes, and Alex 4. Gopher2600 showed the gate
  wrapping round both edges where the harness drew it at the right
  edge. The same picture had Stella at pixel 23 for an x of 20, and the
  skill's checker, a third emulator, agreed. The harness's model of
  the TIA placed a player 3 pixels left of the real chip, the same
  error as the code. Every check compared the code with that model, so
  none failed. Prototype 4 asks SetHorizPos for 3 pixels left (4 for
  Alex, who is drawn double width and so starts a pixel later), and
  its hop table is built for the real timing. `tools/picture.py` now
  agrees with Gopher2600. Prototypes 1 to 3 are kept as they were.
  Their checks expect the offset they have: 3 pixels everywhere, except
  a hop beside the left wall, where their old table happened to be
  right.
- **The room change first took 2,356 cycles of a 2,240-cycle
  overscan:** a frame of 264 lines when a stack went through. Repainting
  only the bands the rooms colour differently, and copying with one
  index, brought it to 2,052.
- **The hand-over rule above,** found by writing the check that walks
  two friends into room 1.

**Checks.** `tools/check_proto4.py`, 36 checks: the gate shut and
drawn, the switch held and let go, through and back with everyone
found where they were, Flicker's switch, the last one out while Flicker
holds the gate, stacks going through, the ledge above the gate, the
rider left on a head, and a soak across both rooms. Prototypes 1 to 3's
checks run on it too, and know that a character in the other room is
not drawn.

| Soak, 8,000 frames | Room changes | Overscan, worst | Vertical blank, worst |
| --- | --- | --- | --- |
| seed 1 | 32 | 3 ticks | 2 ticks |
| seed 2 | 29 | 2 | 7 |
| seed 3 | 27 | 3 | 3 |
| seed 4 | 27 | 3 | 6 |
| seed 5 | 50 | 0 | 2 |

Every frame 262 lines. Gopher2600 runs it at 262 lines and draws
everyone and the gate where their bodies are. Stella reports F6SC.
Bank 0 has 842 bytes free and bank 1 has 1,095.

**What it leaves.** The four prototypes are done. The next work is
the solver half of prototype 3, which must now prove rooms joined by
gates, with the switches' state carried between them. Not tried here:
the pan on entering a room, two players, and gates at other heights.

## 68. Homes Look the Same in Games 1 to 3, and Game 1 Is Drawn True at 262 Lines

**Status:** DECIDED and DONE (2026-11-29, the author). Game 1's source,
tools and manual are changed. Amends #31.

**Question.** Game 1's home is a pad on a platform. Game 2's and
Game 3's is a platform in its owner's colour. The author: "The home
base in Game 1 was feeling too different." Should the three match,
and how?

**Decision.**

- **Home is a piece of the world in your colour, in all three games.**
  Game 1 draws its home set into the platform: 8 pixels wide, one band
  deep, from the standing surface down. The author chose this over a
  thin strip, because it feels like Game 2's and Game 3's homes.
- **Game 1 keeps its missiles to draw it.** Colouring a whole band, as
  Games 2 and 3 do, would also colour Game 1's side walls and the
  blocks beside a home, which share its bands. Doing that properly
  means no drawn walls and ten redesigned rooms. The set-in block
  needs neither: the same record bytes, the same rule (#26), the same
  proofs. It cost no ROM. Its limit is 8 pixels, a missile's widest,
  so Alex's home is half his width.
- **The cast stays two, three and four.** The author asked whether
  each game should have two characters, to free the missiles and the
  ball for other uses. No: the Superchip is only memory, the drawing
  already carries three and four characters on time, Game 2's floors
  and Game 3's stacks, switches and ending need the numbers, and a
  growing cast is the series' own axis (#3). A missile or the ball
  can't be a character in any case: a missile takes its sprite's
  colour, the ball takes the platforms', and both are plain bars.

**What the work found in Game 1.**

- **Everyone was drawn 3 pixels right of their body,** the error #67
  found in Game 3's prototypes: Alex 4, the lights 2. A set-in home
  would have shown it, off its platform's columns. Fixed, for 16 of
  the 29 bytes free.
- **No frame was 262 lines.** The title ran 264, the story screens
  265, play 263 and the closing screen 264. The frame outside the
  picture was a line too long, and three screens each had a line or
  two that ran past its 76 cycles. `tools/headless.py` knew of the
  long lines and never counted a frame. Fixed: VSYNC opens on a line's
  start, the timers are 47 and 30, and three blank-line counts are
  one or two less. Game 2 measures 262.
- **The endless game's heaviest frame had no timer tick to spare.**
  Three ticks moved from overscan, which only waits, to vertical
  blank.

**Checks.** `tools/check_frames.py`, part of Game 1's `make`: the
story game through both ways up, the closing screen, and 9,000 frames
of the endless game, every frame 262 lines, on Game 3's headless
console. The level proofs and `make headless` pass unchanged.
Gopher2600 and a second emulator agree on the frame and on where the
shapes are drawn.

**Still to do.** Game 2 has not been checked for the 3-pixel error.
Game 1's release notes and screenshots outside the manual predate
this.

## 69. Game 3 Begins: the Opening, and How Rooms Are Proved as It Is Built

**Status:** DECIDED (2026-11-29, the author), and the first step DONE:
`games/03-stellas-journey/src/journey.asm`, built and checked by
`make` in that folder.

**Question.** The four prototypes are done (#61 to #67). How does the
game start, and is the solver built before the rooms or with them?

**Decision.**

- **Game 3 opens on Game 2's last picture,** as Game 2 opens on
  Game 1's (#15). Game 2's story ends on its last floor, "Where They
  Meet": the totem, with all three standing home. Game 3 holds on
  that, the totem's ledges lit in their owners' colours. Then the
  lamps go out, the room grows a ladder and new homes, and the view
  climbs to show them. That climb is the first scroll in the series,
  and it is the story's first beat, "A Bigger World", told without a
  word. Fire skips it.
- **The old room is the bottom screen of the new one,** which is the
  kickoff's "rooms from Games 1 and 2 come back, larger". Game 2's
  doors and rifts are left out: they stay in Game 2.
- **Home is a destination** (#31's question for Game 3). The homes the
  three stand on are spent, and the new ones are out of sight above.
  They are coloured ledges, as in Game 2 (#68).
- **The cast is three until Flicker is met.** Flicker waits in another
  room, and down and fire passes over anyone not yet in the cast.
- **The solver grows with the rooms,** one move at a time: walking,
  jumping and blocking first, then riding and the static, then
  switches and gates. One rule is fixed: no room goes into the game
  until a route that finishes it has been played in the cartridge,
  and the build fails if it doesn't end with everyone home. Room 1's
  route is written by hand. Finding routes, and proving what can't be
  done, is the solver's next step.

**What is built.** The opening, room 1 and the cast of three.
`tools/check_journey.py`, 21 checks: the opening frame by frame, fire
skipping it, the hand-over, room 1's route (909 frames, all three
home), and a soak. Every frame 262 lines, in the harness, Gopher2600
and a second emulator. Stella reports F6SC.

**How the opening is cheap.** A room's playfield already comes in four
versions, for the static. A room without static uses the first for
"before it grew": `tools/genroom.py` leaves the grown boxes out of it.
The boxes are solid all along, and nobody moves until they are drawn.

**The finish is the same in every game** (the author, 2026-11-29:
"we need the same finish in each game"). When everyone in the cast
stands home at once (#26) the lamps hold, the sky glows gold and fades
in three steps over 95 frames, as Game 1's does (#40), and nothing
moves. Then the next room loads: the cast at its start, the view on
its homes and then down to them. Gates are for joining the parts of
one larger puzzle, such as the ending. Built and checked: 30 checks
now, with a route for each room and the glow frame by frame.

Room 2 is a draft, to be redesigned when the solver can prove a room
that needs blocking. After the last room the first comes round again,
until there is an ending. (A cold start there took 49 lines to clear
memory and made a frame of 288 lines.)

**The solver's first step** (2026-11-29, `tools/solve.py`). It
searches by playing the cartridge: each move is tried by running the
ROM's own rules (overscan's jobs) on the headless console, with
nothing drawn, which is about fifteen times faster than a frame. There
is no second copy of the physics to keep in step, which is what Game
2's solver needed its audit for (#32). A move is something a player
does (take a character, walk to the next 8 pixels, jump straight or
leaning), played until everyone is at rest. The search is best-first
on how far everyone is from home, and ends when the cartridge itself
says the room is finished. Both rooms are found in about three
seconds, and room 1's route is shorter than the one written by hand.
The routes are kept in `tools/routes.json` and `make` replays them in
the whole cartridge. Still to come: Flicker's stack, the static,
switches and gates, and proofs that something can't be done.

**Rooms go from easy to hard** (the author, 2026-11-29). Rooms 1 and 2
need no cooperation, and that is fine for the start. Each new move is
taught gently, alone, before a later room combines it with the
others.

**Open.** A title, narration, an ending and sound.

## 70. Game 3's Solver: Routes, Dead Ends, and a Film

**Status:** DONE (2026-11-29) as far as the game's moves go today:
`games/03-stellas-journey/tools/solve.py`. Switches and gates wait for
a room that has them.

**Question.** The author: "finish the solver. Happy path, and obvious
dead end detection," and a way to watch what it finds, so the solver
can be tuned from play.

**What it does.**

- **Routes** (`make routes`). A best-first search over a player's
  moves, each played by the cartridge's own rules (#69). Rooms 1 and 2
  take a second each. Room 3, the static room with Flicker, takes
  about a minute and a half and 1,375 states, and its route is 51
  moves and 14 seconds of play: the three stack on Flicker and ride it
  up the rungs and through the static. Nothing in the solver knows
  what Flicker or the static is. `make` replays every route in the
  whole cartridge, and room 3's check also requires that nobody
  touched the static.
- **Who needs help.** Distance from home alone did not find room 3 in
  3,000 states: it climbs everyone to the static and has no reason to
  send Flicker back down. So before a search, each character's moves
  are searched alone, to find how high it gets by itself. Someone
  whose home is above that counts as further away the further its help
  is: Flicker if Flicker is in the cast and it isn't riding, or else
  the nearest friend. Flicker's own way home counts for little while
  anyone still needs carrying.
- **Dead ends** (`make deadends`): the obvious ones, where one
  character alone gets somewhere and can't be got back. For each
  character, everywhere it reaches with nobody else moving is
  explored in full (about 800 places and 45 seconds in room 1).
  Anywhere it can get back from by itself is safe. From the rest, a
  search with everyone helping looks for a way to get it back to safe
  ground. It does not look for dead ends that take two characters to
  make. The three rooms have none.
- **A film** (`make film ROOM=3`): a room's route played in the whole
  cartridge and saved as a GIF.

**What went wrong on the way.**

- The first dead-end search asked, from every doubtful place, whether
  the whole room could still be finished. That is a full solve each
  time, and it ran past ten minutes. The nearer question, can this
  character be got back, is enough and is quick.
- With the exploration capped at 300 places, room 1 reported six dead
  ends on its ladder, all false: the way back from above the totem is
  down to the floor and up again, and the cap cut it off. Explored in
  full, there are none.

**Its own check** (`make checksolver`, `tools/check_solver.py`). A
solver that reports no dead ends is only worth believing if it finds
one that is there. A test cartridge has a room with a pit nobody can
climb out of. The solver must find a route through that room, and
`--dead` must report the pit for each of the three and nothing else.
It does.

**Three rooms filled bank 0.** A room without static was stored as
four copies of its playfield, 512 bytes, and the third room left 74
bytes. Such rooms now share a block, each as one of its four
versions, and bank 0 has 586 bytes free. A room with static still
needs a block to itself, so the question of how the four banks are
used (#65) will come back within a few rooms.

**Rooms 2 and 3 are drafts,** there to give the solver something to
find. Room 3 is prototype 2's room with Flicker in the cast.

**Gates and switches** (added the same day). The game now has stages
of two rooms joined by a gate (`GateTo`): the cast starts in the
first, the homes are in the second, and going through takes two
frames, the gate's and one more to copy the new room's homes. A draft
stage, rooms 4 and 5, has a switch anyone can hold in the first room
and Flicker's switch in the second. The solver's guide for such a
stage: whoever is not yet in the room with the homes is a room and a
gate away, a switch has to be held while anyone is, and when the only
ones left outside are the ones holding the gate open, someone inside
has to take over at the far switch. It finds the stage in 62 states
and seven seconds: one holds the first switch, three go through,
Flicker takes the second, and the last follows.

It also found a fault in the game. The code that loads the next room
had been put between the gate's code and the room setup it used to
fall into, so going through a gate loaded the next room instead. No
room had a gate when it was written. The solver's first route for the
stage "finished" it by walking through the gate into room 1.

**Lessons** (`make lessons`). A room that teaches a move should not be
finishable without it. A room says what it needs in
`tools/genroom.py`, and the search is run with that character never
held, looking for everyone else home. The first version looked for
everyone home, which can never happen if one of them can't move: it
would have passed any room. Rooms 3 and 4 find no way without Flicker
in 1,500 states each. That is evidence, not proof, since the search
is not exhaustive. To show the test can fail: room 2 without Marcus
moving finds a way home for the other two in a second.

**Both banks are nearly full.** Five rooms leave 74 bytes in the
drawing bank and 280 in the rules' bank. Banks 2 and 3 are empty.
Moving rooms' pictures there, with what draws them, is the next
engine job, and it settles #65's open question of how the four banks
are used.

**Still to do.** Tuning from play: the author will watch the films
and play the rooms, and what players find can change the moves and
the guide. Dead ends that take two characters to make.

## 71. The Landing Page: a Box for Each Game, and What Is in the Cartridge

**Status:** DONE (2026-11-29, the author). `index.html`, `site/`, and
an `art/` folder in each game.

**Question.** The landing page described a rule Game 1 no longer has,
offered a ROM with known faults, and was mostly about Game 1. Keep it,
or rebuild it? The author: do what the original Atari marketing did,
"the artwork and description are over the top" and the games are the
graphics they are.

**Decision.**

- **Each game gets a box and a screen, side by side.** The box is a
  painting in the style of the numbered 1980s Atari boxes. Beside it
  is what the box says, written as the catalogues wrote, and then what
  is in the cartridge, said plainly, with a real picture from it. The
  gap between the two is the homage, and nobody is misled, because
  both are on the page.
- **Four boxes, one frame.** Game 1's box already existed.
  Games 2 to 4 have paintings made the same way, composed by
  `site/compose_box.py`, which is Game 1's composer with the title and
  the number as arguments. Each game's `art/README.md` records the
  prompt and the seed. Game 4's box exists before its game does, as
  boxes often did.
- **A table of the arc:** cartridge, cast, world, what is new, and
  home, for all four.
- **Game 1's download is v1.0-rc3,** the build with homes set in,
  drawn true, and every frame 262 lines (#68). rc2.1 stays in
  `downloads/` and is no longer linked. (Removed 2026-12-01, with Game
  2's rc1, so `downloads/` holds one ROM a game; both are in git history.)
- **The footer says how it was made,** in #43's words: generative AI
  models, under the author's direction, reviewed and approved by him.

**Revised the same day,** at the author's request, to the layout of
The Deep Six's page, which he prefers:

- **A painted poster at the top,** full width, with the series' name
  over it: `art/series-key.png`, a dark monolith on a grid floor of
  red and green under one beam of light.
- **Plain type.** The pixel fonts and the scanlines over the whole
  page are gone. Scanlines stay on the game screens only.
- **Each box has its cartridge beside it, moving.** The old hero
  animation is Game 1's screen. Games 2 to 4 have one each, drawn in
  CSS with the cast at its true proportions: the wrap in Game 2, the
  scroll, the static and Flicker's stack in Game 3, and for Game 4,
  which isn't written, colour everywhere and the shapes looking out.
  Each is captioned as an impression, and Game 3's links to the
  solver's film of a real room.

## 72. Game 3: How the Four Banks Are Used

**Status:** DECIDED and DONE (2026-11-29). Settles the question #65
left open. `games/03-stellas-journey/src/journey.asm`.

**Question.** Five rooms left 74 bytes in the drawing bank and 280 in
the rules' bank (#70), with banks 2 and 3 empty. Where do rooms go?

**Decision.**

| Bank | What is in it |
| --- | --- |
| 0 | The frame: vertical sync and blank, who is drawn where, the view |
| 1 | The rules, run in overscan, and the rooms' boxes |
| 2 and 3 | The drawing loop, the characters' pictures, the glow's sky, and five rooms' blocks each |

The drawing loop reads a room's playfield as the beam crosses the
screen, and a cartridge shows one bank at a time, so the loop has to
be in the bank the playfield is in. Banks 2 and 3 each hold a copy of
it: the same code at the same addresses, from one macro. Bank 0 calls
the copy in the room's bank through six bytes at $FFD0, as it calls
the rules through $FFE0 (#66). A stage's two rooms can be in
different banks.

That is ten blocks: ten rooms with static, or up to forty without.
Bank 0 went from 74 bytes free to 2,327, which is where a title,
narration and sound can go.

**What moving it found.**

- **The way back is 16 cycles longer** than a plain return, and after
  the busiest last line of a picture the first line of overscan began
  a line late: a frame of 263 lines, three times in a route of 900
  frames. Overscan now begins inside the drawing bank, before the
  return: its first line, its timer and the blanking.
- **The way in is longer too.** The call and the first band's setup
  come after the vertical blank's wait, so the wait is one timer tick
  shorter (41) and the picture starts on the line it always did.
  Gopher2600's picture of a frame is the same, pixel for pixel, as
  before the move.

**Checks.** The game's 38 checks pass. A test build with the rooms
spread over both drawing banks passes them too, with the gate stage
crossing from one bank to the other. Stella reports F6SC, and
Gopher2600 and a second emulator count 262 lines.

**Left.** The rules' bank has 266 bytes free. The rooms' boxes and
tables are about 600 bytes of it for five rooms, so they will need to
move, or the rules to be trimmed, at around eight rooms.

## 73. Game 3: the Room List, and Room 3

**Status:** DECIDED (2026-11-29) as a plan the author can change:
`games/03-stellas-journey/ROOMS.md`. Rooms 1 to 3 are built.

**The list.** Ten rooms, following the creative brief's beats, each
teaching one thing before a later room combines it (#69): the tall
world, touch, heads, the static, Flicker, the stack, a gate and a
switch, Flicker's switch and the edges, everything together, and the
last gate, which only Flicker can hold open. Then an epilogue with
three and the closing screen. `ROOMS.md` also lists the narration
before each room, as drafts for the author to rewrite.

**A room goes in when** the solver's route replays in the whole
cartridge, it has no obvious dead end, and, if it teaches a move, it
can't be finished without it.

**Room 3, "Shoulders,"** is the first room designed against the tools.
Alex and Stella must not be able to get home alone.

- The first version failed that. Alex's home was meant to need a
  tower of two. The solver walked him up by himself: the step,
  Marcus's home ledge, his own, 8 du at a time. Nobody had noticed
  the three ledges made a stair.
- So `make lessons` gained a second kind of lesson: a room names who
  must not get home alone, and everywhere that character can get to
  with nobody else moving is explored. Its home must not be there.
  Unlike the search for a way to finish without Flicker, this one is
  a proof, as far as it goes.
- The second version passes: 184 places for Stella and 76 for Alex,
  and neither's home among them. No dead ends.
- The solver also showed the tower of two was never needed: Stella
  can stand on the step for Alex. And it found a move nobody
  designed: if Alex jumps with Stella on his head she drops, and he
  lands on hers. The room is named for what it turned out to teach.

**A home can be a pair of ledges.** The playfield is mirrored, so a
home off the centre has a twin. Both light, and standing on either
counts. It needed no change to the game: the home's box runs from
the left of one to the right of the other, and nobody can stand in
the gap.

**The rules' bank is the next limit.** Six rooms leave it 150 bytes.
About 75 bytes a room are tables that are only copied when a room is
entered (its BandStart, homes, spawns), and those can move to bank 0
with the code that copies them. That is the next engine job, before
room 4.

## 74. Game 3: the Memory Hunt, and the World Turned Over

**Status:** DONE (2026-11-29) in Game 3. The author: "the flip upside
down ... cognitively it's hard for the brain to work out, so adds free
depth," and wants it in Games 2 and 3 as it is in Game 1. Game 2's is
next (see the end).

### The memory hunt

**Console memory.** The Superchip's 128 bytes had 2 free. 42 of them
held a copy of the room's BandStart and solids, made on entering a
room so physics could read them fast. Physics now reads BandStart
through a two-byte pointer, a cycle slower, and the solids in place.
41 bytes are free.

**The rules' bank** had 150 bytes free with six rooms. The code that
enters a room, and the tables only it reads (homes, spawns, casts,
the static's box and bands), moved to bank 0: the rules ask for a
room by a flag, and bank 0's `RoomJob` sets it up when they come
back, in the same overscan. 842 bytes are free, and a room now costs
the rules' bank about 80 bytes, not 116. The frame after a gate, which
#70 added to copy the new room's homes, is gone: there is time for
them in the gate's own frame now that nothing copies a band table.

### The world turned over

**Only the picture turns.** The rules know nothing of it, as in
Game 1 (#13). So every room's proof holds either way up, and the
solver's routes play unchanged.

**How.** The drawing reads a room's tables by a band's number.
Exclusive-or with 31 turns a band's number over, so one byte, `FlipR`
(0 or 31), does it, for five cycles on the drawing loop's busiest
line. The tables' pointers no longer carry the view's offset, which
also took 16 cycles out of VSYNC. A character's top is mirrored and
its picture comes from a second page whose rows run the other way.
For now the console's colour switch turns the world over (B&W is
upside down), until the game has an ending to do it.

**What it found.**

- **A sprite shows a line and a half below its du.** The right way up
  that stands a character on its ledge. Mirrored exactly, it hung
  characters two lines clear of the ledge above them. Turned over,
  everyone is drawn a du higher.
- **A hop on a band's line.** The second sprite moves between
  characters on lines the drawing keeps clear of a band's boundary.
  Turned over the boundaries fall on other lines, a hop landed on
  one, and the drawing never fetched another band: the bottom of the
  screen repeated one band. The lines to keep clear are now worked
  out for either way up.
- **Vertical blank ran out.** With four characters and a tower, it
  was already within a timer tick of its limit, and the flip and the
  move to the drawing banks (#72) added about 120 cycles: frames of
  263 lines in the static room. What bought the time back:
  the wait for vertical blank's end moved into the drawing bank,
  after the way in and the first band (a whole tick); the sprites'
  fine shift, HMOVE, happens on the picture's own first line and not
  on a line of vertical blank (76 cycles); and the loop that places
  the characters is two loops from one macro, one each way up, so
  neither tests which.

**Checks.** Two consoles with the same stick, one turned over: every
character in the same place frame for frame, and each of 134
pictures the other's top for bottom, the playfield du for du and the
characters a du higher. The static room's route and random play with
four characters, each way up: every frame 262 lines.

**The tightest place in the engine is vertical blank with four
characters on screen.** On the heaviest frame of the static room's
route it has one timer tick spare the right way up, and turned over
it ends on the timer, with the 45 cycles left in the wait's line to
spare. Overscan there has two ticks, and none in random play with
four. About 560 of vertical blank's 2,688 cycles go on choosing who
shares the second sprite (PickOldest, Separable, OrderPair, HopAfter),
which is where the next saving is.

### Game 2 next

Game 2 has no flip (#13 was Game 1's). Looked at, not built:

- Its drawing loop steps through twelve bands with `iny`. Stepping the
  other way from band 11 is a branch on a flag, a few cycles on a line
  with twenty to spare.
- Its characters have eyes on a fixed row. Turned over, the row
  differs for each, so each sprite needs its eye row in memory: three
  bytes, and one for the flag. The README says four are spare.
- The story needs somewhere to turn: after the last floor, as Game 1
  does, with the floors played again turned over.
- Its checks (the walkthrough in `tools/headless.py`) describe the
  story ending at the score, and would need to follow it round again.


---

## 75. Game 2: the World Turned Over

**Status:** DONE (2026-11-29), Game 2 v1.0-rc2. The author asked for
the flip in Games 2 and 3 as it is in Game 1: "I feel this is
important." #74 built Game 3's. This is Game 2's.

### What the player gets

- **The story.** After the eleventh floor and the last narration, the
  tower turns over and the eleven floors come again upside down, with
  no narration between them, as Game 1's rooms do. Then the last line
  once more, and the score: one time for both ways up.
- **The endless game** throws for which way up each floor arrives.
- **Only the picture turns** (#13, #74). The rules, the homes and the
  joystick are the same, so the proofs in `check_levels.py` hold
  either way up without being run again.

Game 1's second time through also moves the lights (its remix). Game
2's does not: the same homes, seen from the other side.

### How

One byte, `Flip`, is $7F turned over and 0 upright. It took the place
of `ActiveM1`, a loop bound that was always 2, so no memory was added:
the stack has the 3 bytes to spare it had.

- **Bands.** The kernel reads twelve bands by number. Turned over it
  starts at band 11 and steps down.
- **Sprites.** The kernel counts lines in X and tests each sprite's row
  as X minus the sprite's top. Turned over, X starts at 32 and each test
  exclusive-ors it with `Flip` first, which is 95 minus the line: the
  rows come out last first, eyes and all, for 3 cycles a sprite. Tops
  are stored one line lower, so feet still overlap their ledge by a
  scanline (#74 found the same in Game 3).
- **The shared sprite.** In two players, two characters share a sprite
  when one is clear above the other, and it hops between them
  mid-frame. Turned over the lower one is drawn first, so the pair is
  swapped and the hop's line worked out from the lower one's top.

Bank 0 had 71 bytes free and has 15.

### What it found

- **Every character stood 3 pixels right of its box.** The fault Games
  1 and 3 had (#67): the TIA draws a player 3 pixels right of where the
  usual positioning routine puts it. Measured in Stella, fixed in
  `SetHorizPos`. Alex, double width, is one pixel more and still is.
  Game 2's own picture tool had the same wrong sum, so its pictures had
  agreed with the code.
- **The shared sprite's second character was 6 pixels left of the
  first.** The mid-frame positioning stores without `,x`, two cycles
  quicker than `SetHorizPos`, and nothing allowed for it.
- **The first line of the picture showed the first band being loaded.**
  Nothing to see while a floor's top band was black. Turned over, the
  top band is the brightest. The beam now comes on a line later, in
  horizontal blank.
- **A fetch past the tables.** On its last line the kernel fetches a
  band it never draws. Upright that is 12 bytes on. Turned over it was
  255 bytes on, which for floor 10's rift table was $FFFA: two bytes
  from the address that switches banks. Turned over, the last line no
  longer fetches. The build now fails if bank 0 fills to the hotspot,
  and the harness fails if a bank changes anywhere but in the stubs.
- **A world swap could run a line long, and did in rc1.** The soak,
  dealt different cards by the new checks, found one frame of 263
  lines in 7,046. It was not the flip's: UP in a rift paints the sky
  in vertical blank, on top of two joysticks and the sprites'
  positioning, which is slowest at the right edge. On floor 10 with
  Stella at x 149 that frame was 102 cycles over in rc1. Two things
  bought it back. The sprites' fine shift (HMOVE) and its wait moved
  to the kernel's first line, as Game 3's did. And the sky painter,
  which asked which world it was on every band, has a loop for each
  world and adds the breath and the clock's shadow once: 23 cycles a
  band, from 37. The same frame has 110 cycles to spare, and the
  harness now tries a swap on every rift floor with everyone at the
  right edge, either way up, with and without the clock's shadow.
- **The kernel's loop grew past its own branch.** The band-boundary
  stores moved out of the loop, which also made an ordinary line two
  cycles quicker.

### Checks

`tools/headless.py` now:

- plays the story through both times, 22 floors, and the score;
- runs two consoles on the same joysticks, one turned over, on six
  floors with one and two players: the same places frame for frame,
  and each of 36 pictures the other's top for bottom to within 1% of
  its pixels (a band's first line and a sprite at the far left follow
  the beam, not the world);
- finds Stella's eyes on the second row from her head, either way up;
- sees the endless game deal floors both ways up;
- turns floors over at random in the soak, so the frame and line
  timing checks cover both;
- swaps worlds with everyone at the right edge (above).

The floor proofs pass unchanged, and the Atari checker (Stella's TIA)
shows 262 lines and each character on its box, either way up.

### Not done

- Alex's one pixel.
- A moment for the turn itself. Game 1 shows the first room once more
  in a glow before it turns. Game 2 goes straight from the narration to
  floor 1 upside down.
- The landing page's animation for Game 2 does not show the turn.

---

## 76. Game 3: the Series' Shape

**Status:** DONE (2026-11-29) for the six rooms built. The author:
"Games 1 and 2 are consistent, so let's finish Game 3 and see if we can
do the same." The same is: the story's rooms doubled by the world
turning over, and an endless game of rooms at random on a clock that
shortens, ending on a score.

### What is in

- **The title** is the opening's first picture (Game 2's last, #15),
  held until fire. SELECT changes between the story and the endless
  game, shown as Games 1 and 2 show it: the sky goes ember. RESET keeps
  the choice. There is no wordmark yet. It needs a text kernel, which
  the narration needs too, and they will come together.
- **The story** turns the world over after its last room (#74's flip,
  which was on the colour switch until now) and plays the rooms again.
  After the last one the second time: the run's time.
- **The endless game** deals stages. A stage is a room, or two joined
  by a gate. Each comes one way up or the other, never the same stage
  twice running. When the clock runs out: stages finished, and the
  time.
- **The score** is Game 1's six digits, by way of Game 2's.
- **The run's clock** counts seconds of 64 frames, as Game 2's does,
  and only while the stick is live: not on the title, in the opening,
  in a room's hold on its homes, or in the glow.

### The clock is the series' rule, with a floor for each stage

Games 1 and 2: 45 seconds, two fewer each room, never under twelve.
Twelve works there because every room fits one screen. Game 3's rooms
are two and a half screens tall, and one stage is two rooms. So the
least is each stage's own, kept in `tools/genroom.py` beside the room:
20, 12, 12, 26 and 32 seconds for the five stages. The build fails
unless the solver's route for a stage, played in the cartridge, fits
in three quarters of its least.

In a stage's last sixteen seconds the sky pulses ember, sixteen frames
on and sixteen off. That is Game 1's red pulse in the endless game's
own colour. Game 2 darkens its sky, but its sky is twelve bytes of
memory; Game 3's is a table in the cartridge for each room.

### What it found

- **VSYNC is three lines and no more.** The clocks went there, the
  only place with time left in a frame of four characters, and their
  tick ran 263-line frames once a second. The two clocks now take a
  frame each, neither a frame the static moves on, and the timer that
  ends VSYNC was moved from 184 cycles to 200: the work was never the
  limit, the three lines are.
- **The score's exit was a frame of 68 lines.** Setting the title up
  again takes fifty lines. It now happens inside the score's last
  frame, below the digits, on a timer set to that frame's end.
- **The harness never held RESET.** Its model of the stack did not
  clear VSYNC the way the console's does when the reset wipes the TIA,
  so a reset hung it. Fixed in `tools/vcs.py`.
- **`make checksolver` had not built since #72.** Its test cartridge
  was generated without the two drawing banks.

### Checks

69, from 44. New: the title and its switches; the endless game's deal
over 30 stages (every stage, both ways up, never twice running, each
clock right, the count right); both clocks counting; the ember pulse;
the clock running out; both score screens' digits; the way back to the
title; the story played through both ways up on the solver's routes,
and its time against the frames the stick was live.

### Not done

- Rooms 4 to 10, the narration, the ending, sound, two players.
- The story's clock on the left difficulty switch.
- A best run kept while the console is on, which I suggested for this
  game. The memory is there (29 bytes free in the Superchip).

---

## 77. Game 3: Room 4, "The Stutter"

**Status:** DONE (2026-11-29). The static, met without Flicker: touch
it and you are back at your last lamp. The room's lesson is that going
back on purpose is a move.

### The room

The static is a sea along the bottom, wall to wall. The three start on
a wide shelf. Stella's and Marcus's homes are steps up from it. Alex's
is under it, 16 du over a lower platform that is wider than the shelf.
He needs Stella's head there, because his jump is 10, and from the
lower platform there is no way back up (48 du). So whoever lends Alex a
head then walks off the platform into the static, and is on the shelf
again.

Alex is too wide to leave the lower platform: its ends are inside the
walls less his width. That is not a trap, since his way on is a
friend's head and any friend can come down to him.

The clock's least for this stage in the endless game is 20 seconds. The
solver's route takes 8.

### What the solver needed

The solver found nothing in 6,000 states, twice, though the route
played by hand worked. Its guide was wrong for this room:

- **Who needs help.** It asked only who could not climb as high as
  home. Alex's home is below where he starts. A character now also
  needs help if it has been everywhere it can go alone and home was not
  one of the places.
- **The static as a way back.** Walking into it looked like walking
  away. With static in a room and no Flicker, home is now also measured
  by way of the static and on from the last lamp.
- **Help is near home.** With no Flicker, a friend near Alex's home is
  worth more than one near Alex, and a helper's own way home counts for
  little while someone waits.

With those it found a route of 24 moves.

### Checks

- `make lessons` can now search a room with its static switched off
  (`"static": True`). Room 4: no way to finish in 1,500 states, which
  is evidence and not proof. Alex cannot get home alone from any of the
  130 places he can reach, which is proof as far as his own moves go.
- `make deadends` reported Alex at the lower platform's right end. It
  was a false alarm: Stella walks down and he gets home from her head.
  A way on to the character's own home now counts as a way out.
- The cartridge check of the static used on purpose replaces "nobody
  touched the static" for rooms without Flicker.
- The run clock's check failed by two seconds with a seventh room. The
  clock was right: all 111 ticks landed on their frames. The check
  allowed 2 seconds over 12 stretches of play, each of which can round
  by one. It now checks every frame.

72 checks pass.

## 78. Game 3: Room 6, "Headroom", and the Stack's Head

**Status:** DONE (2026-11-30). The stack's outline has to fit the gap
going up, not only walking. Room 6 teaches it.

### The stack's head

A stack jumps as one: Flicker at the bottom rises, and the riders are
carried. Only the bottom's own head was tested against the solid box
above it, so riders passed up through a ceiling that Flicker passed
under. Walking already tested every member, so the rule was half kept.

Now the bottom of a stack bumps with the whole stack's height, and a
box is over it if it is over any member. The stack stops under the
ceiling as one character would.

Known limit, not fixed: a rider over a narrow solid's top while its
base falls past the solid's side. Room 6 is drawn so it can't happen
(the ceiling is 24 px clear of anywhere a stack climbs).

The static room's old route used the bug, so it was found again (66
moves).

### The room

A band of static runs wall to wall over the floor, and the only way up
is Flicker's stack: from the floor to a step, and from the step up
through the static to a walkway. Each is 16 du, Flicker's jump. Over
the step hangs a solid ceiling with 16 du of room under it.

The four are 4 du (Flicker), 3 (Alex), 6 (Marcus) and 9 (Stella) tall,
so Flicker can carry Stella and Alex (16), or Alex and Marcus (13), but
never Stella and Marcus (19) and never all three. It is two trips at
least, and the player has to sort the riders by height. The walkway
stops short of the walls, so Flicker can step off an end and go back
for the others. Its ends rise to a ladder of homes.

The clock's least for the stage in the endless game is 48 seconds. The
route takes 15.

### What the solver needed

The general search stalled, so this room was found in stages, each with
its own goal and guide: Marcus and Alex aboard, the two home, Stella
aboard, Stella home, Flicker home.

That route was found on a test cartridge of two rooms, and failed in
the real one. Characters nobody holds move every other frame, so a
route depends on which frame it starts on. The real cartridge reached
room 6 one frame off. The solver now has a move `wait` (one frame),
and the route starts with it. A change to an earlier room's route can
move room 6's start by a frame, and then `make` fails and `make routes`
finds it again.

The route also had Marcus step off his home into the static and come
back to his own lamp, a wasted move the cartridge check caught ("nobody
touched the static"). In a room with Flicker and static, the solver now
refuses a move that sends anyone back, so it can't find such a route
again. The last moves were found again without it.

When a later room had no route, the solver used to lose the routes it
had just found. It now keeps them and stops.

### Checks

- `make lessons`: no way to finish room 6 without Flicker in 1,500
  states, which is evidence and not proof.
- `make deadends`: none in room 6, from the places each of the four
  can reach alone (99 to 791).
- 75 checks pass.

## 79. Game 3: Room 7, "Hold the Door"

**Status:** DONE (2026-11-30). The draft gate stage becomes room 7.

### The room

Two rooms joined by a gate at the floor. The cast starts in the first,
and the homes are up a ladder in the second. Each room has a switch on
a stepped pyramid, and either switch holds the gate open while someone
stands on it. So one holds the first switch while the others go
through, one of them holds the second, the one left behind follows,
and they climb home.

The draft's second switch answered only to Flicker. That is room 8's
lesson ("Flicker's own switch"), so here both switches answer to
anyone. It also removes a trap: with Flicker's switch, leaving Flicker
behind on the first switch meant nobody could hold the door for it.

The clock's least for the stage in the endless game is 32 seconds. The
route takes 18.

### What changed in the tools

- The solver's guide for a gated stage let the characters already
  through put off going home only for Flicker's switch. Now it does so
  for any switch someone inside can hold, while anyone is still
  outside. With that it found a route of 54 moves in 345 states.
- The cartridge check that the four went through the gate one at a
  time failed on a route where a `take` passed through the first room
  and back with nobody new across. That is not a fault. The check now
  asks that all four come through and nobody goes back.

### Checks

- `make deadends`: none in room 7.
- No lesson to search for: the gate opens only while a switch is held,
  so the room can't be finished without holding the door.
- 75 checks pass.

## 80. Game 3: Room 8, "The Edges"

**Status:** DONE (2026-11-30). Flicker's own switch, and the first
sight of the structures of light.

### The room

A stage of two rooms, as room 7, but the second room's switch answers
only to Flicker. So the last one through needs Flicker on the far side
holding the door. Whoever holds the first switch must not be Flicker,
or must trade places with someone who comes back for it. Room 7 taught
holding the door. Room 8 asks who holds it.

- **The first room:** the cast on the floor, the gate at the right, and
  a switch anyone can hold on a pyramid one step taller than room 7's.
  High over it, out of reach of any stack, is a lattice of ledges: the
  structures of light. The stage opens with the view on them, holds,
  and comes down to the cast.
- **The second room:** Flicker's switch on a pyramid, and from it a V
  of 8 du steps that opens outwards and up to the four homes, which
  alternate between the outer ends and the inner steps.

The lattice was first over the homes in the second room. The view
never went above du 84 there, and the lattice was at 8 to 72, so it
was never seen. A room can now give its opening pan's top
(`"pan_top"`), and the first room's is 0.

The clock's least for the stage in the endless game is 36 seconds. The
route takes 20.

### What it costs

The rules' bank (bank 1) has 220 bytes free, down from 466 before the
two rooms. Every ledge costs it 4 bytes and every room 33 for its band
table, even the ledges nobody reaches. Rooms 9 and 10 will need some of
the rules' room tables moved to bank 3, which has 2,736 bytes free.

### What changed in the tools

- `tools/genroom.py` wrote a table of where each room's bands begin
  (`BandAt`), one byte each. With ten rooms it passed 255. Nothing read
  it, since the cartridge uses two-byte pointers, so it is gone.
- `make film` counted rooms one at a time and stopped at the second
  room of a gated stage, which has no route of its own. It now goes
  stage by stage.

### Checks

- `make lessons`: no way to finish room 8 without Flicker in 1,500
  states. That is also true by the rules: without Flicker, whoever
  holds the first switch can never follow.
- `make deadends`: none in room 8.
- 78 checks pass.

## 81. Game 3: Room 9, "The Question", and Room for It

**Status:** DONE (2026-11-30). Everything together: heads, a gate, the
static and Flicker's stack.

### Room for more rooms

The rules' bank (bank 1) had 220 bytes left after room 8. Physics reads
the room's ledges from it every frame, at 4 bytes a ledge and 33 a
room, so rooms 9, 10 and the epilogue would not fit.

`MarkLamps` (who stands on their home, and who holds the switch) runs
once a frame, last, and is the only reader of the switch tables. It
and its helper `AtHome` moved to bank 3, a drawing bank with room to
spare, with the switch tables and copies of four 4-byte character
tables. Bank 1 ends the rules' frame with a jump to a window at $FFEA.
The window switches to bank 3, which calls `MarkLamps` and switches
back. The stack goes no deeper than before, which matters: the stack
has no two bytes to spare. Overscan's worst case is unchanged (8 ticks
spare).

Bank 1 went from 220 bytes free to 490. With room 9 it has 306. Bank 3
has 1,268, enough for two more blocks of pictures.

Going to a 32K cartridge was the other way. It would change Game 3's
place in the series (4K, 8K, 16K), so it waits until 16K truly runs
out.

### The room

- **The first room:** the gate on the right, and the switch, anyone's,
  24 du over the pyramid's top step. Nobody jumps that high (Stella 21,
  Marcus and Flicker 16, Alex 10), so whoever holds it stands on a
  friend's head to get there.
- **The second room:** a band of static wall to wall over the floor,
  and under it the switch, anyone's. The homes are over the static, so
  only Flicker's stack crosses: from the switch up 16 du to a step
  inside the static, and 16 more to a deck clear of it. A ladder of
  8 du steps climbs from the deck to the homes.

The stage's least clock in the endless game is 40 seconds. The route
takes 19.

### How the route was found

The solver's own search found nothing in 8,000 states. As for room 6,
it was found in stages, each a search with its own goal and guide:
someone on the first switch (Stella, from Alex's head), the other
three through the gate, someone holding the second switch while
Stella follows, Flicker carrying all three across the static, the
three home, and Flicker home. 71 moves.

These staged searches are scripts outside `tools/` for now, so `make
routes` can't find rooms 6 and 9 again. It keeps their routes and
stops. They should become part of the solver.

### Checks

- `make lessons`: no way to finish room 9 without Flicker. It is also
  true by the rules: nobody else crosses the static.
- `make deadends`: none in room 9.
- 81 checks pass.

## 82. Game 3: Room 10, "The Cost"

**Status:** DONE (2026-11-30). Four, then three. The story's turn.

### The room

Two rooms joined by the last gate.

- **The first room:** the four on the floor, the gate at the right, and
  Flicker's switch on a pyramid, with a box of static over it. Only
  Flicker can stand there, and only Flicker can hold that switch.
- **The second room:** a stepped ziggurat whose three top tiers are the
  homes: Alex's, then Marcus's, then Stella's at the top. There is no
  switch, and no home for Flicker.

So Flicker climbs into the static and holds the door, and the three
walk out. Rooms 7 and 8 taught the player that someone holds the door
for the last one through. Here nobody can: the far room has no switch,
and the near one answers only to Flicker. The room is finished with the
three home and Flicker still holding the door.

The stage's least clock in the endless game is 24 seconds. The route
takes 13.

### What the engine needed

A room was finished when everyone in the cast stood home. Now it is
finished when everyone in the cast who has a home in that room stands
home. A table in bank 3, `DoneMask`, gives each room's characters with
a home (all four for a room without homes, which can't be finished
from). Every room before this one gives the whole cast a home, so
nothing else changes.

The solver's guide for a gated stage counts only those who need a home.
Before, it pulled Flicker towards the gate.

### The proof that Flicker can't follow

The creative brief asks for the solver to prove all four can't get
out. It follows from three facts, and `make` checks all three at the
end of the route: the only switch on the gate is in the first room,
only Flicker can hold it, and the second room has none. The gate is
open only while someone stands on a switch. So Flicker can never be in
the second room with the gate open behind it, and can never reach it.

### What it costs

Bank 1 has 182 bytes free, bank 0 has 390 and bank 3 has 732. The
epilogue room fits. Bank 0 must still find room for the narration and
sound, which may mean moving more of its room tables to bank 3.

### Checks

- The route check asks for the three home, not four.
- New: Flicker can't follow (above).
- The gate check's least number of crossings now depends on how many
  cross.
- `make lessons`: no way to finish room 10 without Flicker.
- `make deadends`: none in room 10.
- 86 checks pass.

## 83. Game 3: the Epilogue, "Three"

**Status:** DONE (2026-11-30). The three without Flicker. The story's
last room, before the closing screen.

### The room

A band of static hangs in the middle of the room, under a small
ziggurat of the three homes, an echo of room 10's. Under the static is
the step a stack once jumped from, straight up through it. Now it leads
only into the wall. The way is round, by stairs at the sides.

The static's band can't hold a step, so the stairs have a gap of 16 du
there. Stella (21) and Marcus (16) jump it. Alex (10) can't, and the
step under the gap is wide enough for him to stand beside a friend and
climb onto their head. That is room 3's lesson again, gently, with
nobody to carry them.

The first draft had a step only Alex's width. He could never stand
beside a friend there, so nobody could lift him. The solver found no
route, and a search of where each character reaches alone showed why.

It is the last stage: after it, the world turns over and the rooms come
again, and at the end the score. In the endless game it is a stage like
any other. Its least clock is 20 seconds. The route takes 7.

### The checks

The cartridge check of a three-character room with static asked that
someone go back through it on purpose, which was room 4's lesson. Here
the static is a wall. `tools/genroom.py` now marks the rooms whose
static is the way back (`BACK_ROOMS`, an equate, so no ROM), and the
check asks it only of them. Everywhere else, nobody may touch it.

As for rooms 6 and 9, the route was found in stages: Alex up the gap
from Stella's head, then everyone home. 21 moves.

- `make lessons`: Alex can't get home alone from any of the 146 places
  he reaches.
- `make deadends`: none.
- 89 checks pass.

### What is left, and the space for it

| Bank | Free |
| --- | --- |
| 0, the frame | 341 bytes |
| 1, the rules | 86 |
| 2, drawing | 48 |
| 3, drawing and annex | 214 |

Still to build: the closing screen (static falling like snow), the
narration between rooms, the wordmark and sound. The narration alone is
about 600 characters of text. That does not fit in what is left of
16K without moving or packing a great deal.

## 84. Game 3 Goes to 32K

**Status:** DECIDED and DONE (2026-11-30). The author chose it. Game 3
is now a 32K cartridge, F4 bankswitching with the Superchip (F4SC), in
place of 16K F6SC.

### Why

With the ten rooms and the epilogue built, 16K had 341 bytes left in
bank 0, 86 in the rules' bank and 214 in bank 3. The closing screen,
the narration (about 600 characters), the wordmark and sound need 1 to
2K. Packing them into 16K would have meant cutting sound or the
narration. The other choices were to stay at 16K and pack hard, or to
drop the narration screens.

It changes the series' line from 4K, 8K, 16K to 4K, 8K, 32K. It is
still a plain bankswitched cartridge with extra RAM. There is no
coprocessor doing the 2600's work, which the author ruled out on
2026-11-29.

### What changed

- **Eight banks.** F4's hotspots are $1FF4 to $1FFB, two lower than
  F6's, so each bank reserves eight bytes there. Banks 0 to 3 are as
  they were. Banks 4 to 7 are empty, each with the Superchip's window,
  ColdStart's bytes at its address, and the vectors: 3,784 bytes free
  in each.
- **Annex3**, the window bank 1 calls MarkLamps through, ended at $FFF5,
  which is now a hotspot. It moved to $FFC4. Bank 1 loses the 28 bytes
  under it (58 free), and the build now stops if bank 0, 1 or 3 runs
  into its window.
- **The tools:** the headless console picks its hotspots by the ROM's
  size (the prototypes stay F6), and `make` expects 32K.

All 89 checks pass, with the same timing as at 16K. The prototypes'
checks and the solver's own check pass too.

### What it leaves

The new banks are for the closing screen, the narration, the wordmark
and sound. The rooms' tables are another matter: physics reads them
every frame from bank 1, which is nearly full. More rooms, or richer
ones, need a second rules bank: the same rules code in another bank
with the other half of the rooms' tables, chosen per room the way the
drawing bank already is.

## 85. A Second Rules Bank for Game 3

**Status:** DECIDED and DONE (2026-11-30). The author chose it, to
make room to revisit the rooms.

### Why

Physics reads the room's boxes every frame, so the boxes have to be in
the bank the rules run in. After decision #84 that bank had 58 bytes
left, and the room tables (each room's 33 band starts, its solids and
four bytes per box) took about 1,400 bytes of it. The eight new banks
could not help while the rules lived in one. Box numbers were also one
byte across every room, and 224 of the 255 were used.

### What changed

- **Banks 1 and 4 are the rules,** the same code at the same addresses
  in both (the `RULESBANK` macro, expanded twice), as banks 2 and 3
  already are for the drawing. Each bank has the boxes of a group of
  rooms. Rooms 1 to 6 are in bank 1 and the rest in bank 4.
  `tools/genroom.py` picks the split so the larger group is as small
  as it can be, and never splits a stage, because a gate changes the
  room without going back through bank 0's choice of bank.
- **The tables line up.** `genroom.py` pads both banks' tables to the
  longer one's length, so everything after them has the same address
  in both banks. The build stops if the two banks don't end at the
  same address.
- **Each group numbers its own boxes,** so each has 255.
- **Bank 0 picks the bank** when a room is entered (`RulesBank`, into
  a Superchip byte), and its Overscan call reads that bank's hotspot,
  as DrawTramp does for drawing. It moved three bytes down, to $FFDD.
  MarkLamps in bank 3 returns the same way, to whichever rules bank
  called it.
- **The solver** runs the rules in the room's bank. Its own check's
  trap room now runs from bank 4.

Banks 1 and 4 have 684 bytes free each, about 1,370 in all for rooms:
more than ten rooms' worth at today's sizes. Banks 5 to 7 stay free.
All 89 checks pass with the same timing, as do the prototypes' and
the solver's checks.

### What it leaves

If the rooms outgrow two banks, a third rules bank is one more
`RULESBANK` line and one more file from `genroom.py`. Each adds about
1,400 bytes for rooms.

## 86. Room 5, "Half Here", and the Stages' Own Clocks

**Status:** DONE (2026-11-30). The first room revisited after decision
#85 made room for it.

### Room 5

Room 5 was prototype 2's static room, a test climb standing in for
the room `ROOMS.md` plans: Flicker, met. "Half Here" replaces it.

- **Flicker waits above a strip of static** hung over the middle of the
  room, on a ledge in view from the start. The three start on the
  floor below. Flicker walks down through the strip to meet them, the
  thing nobody else can do.
- **The only way up goes through the strip:** from the launch ledge to
  the ledge under it, then to the ledge over it, 16 du each, which is
  Flicker's jump. Anyone else who jumps into it is back at their lamp,
  so the first try is the lesson, as in room 4.
- **The floor's climb is 16 du steps.** Stella and Marcus reach the
  launch by themselves. Alex, whose jump is 10, rides Flicker or a
  friend's head. Nothing hangs over the way up, so Flicker can carry
  as many as it likes. Room 6 is where height starts to matter.
- **The homes** are a short ladder above the strip, with Flicker's in
  the middle.

The solver found a route with a staged search (one rider at a time:
Alex, Stella, Marcus, then Flicker home), 72 moves and 21.8 seconds
against a least clock of 30. `make lessons` finds no way to finish
without Flicker, and `make deadends` finds none for anyone. The old
static room stays in `tools/genroom.py`, because prototypes 2 to 4
are built from it.

### The stages' own clocks

Every room's `"clock"` in `tools/genroom.py` was dropped when the room
was built, so each stage's least clock in the cartridge was 45 seconds
and the check held the routes to that. It now passes through. The
endless game's clock still starts at 45 and drops two a stage, but
never below the stage's own least: 12 for rooms 2 and 3, 20 for rooms
1 and 4 and the epilogue, 48 for "Headroom", and so on. Every route
still leaves a quarter of its clock to spare.

## 87. Rooms 2 to 4, Taller

**Status:** DONE (2026-11-30). The author asked to revisit the early
rooms after decision #85 gave the rooms more space.

### Why

Room 1 says the world is bigger than the screen. Rooms 2 and 3 then
sat in the bottom third of theirs, so the view hardly moved, and each
was a single move. Room 4 left the top 40% empty. Each room keeps its
lesson. What changed is the journey around it.

### What changed

- **Room 2, "In the Way":** the same start, three in a row on the
  floor, and the same finale, Alex home first and the others up over
  his head. The finale moved to the upper third, and a switchback of
  8 du steps leads to it: out to the walls, in to the middle, out and
  in again. All three can climb it alone, but the steps are narrow,
  two of them as wide as Alex, so whoever is in front is in the way.
- **Room 3, "Shoulders":** the head-stair twice. Low down, Alex needs
  Stella's head to reach a shelf 16 du over a step. The step was
  widened to 48 px so she can stand on it beside him. Then a staircase
  anyone climbs alone leads to a landing with the old room 3 on it:
  Alex's home 16 du over a step, and Stella's 24 du over Marcus's. The
  landing first ran wall to wall, and `make deadends` found the trap:
  ledges are one-way, so whoever climbed before boosting Alex could
  never come back down for him. It now stops 8 px short of each wall.
- **Room 4, "The Stutter":** the lower half is as it was: the static
  sea, Alex's home in the pit, and a helper who jumps into the static
  to get out. Stella's home is now at the top of the room, a long
  climb. A lamp is the last home stood on, so if she goes home first
  and then down to help Alex, the static takes her straight back up.

### Checks

The general solver found rooms 2 and 4. Room 3 needed a staged search:
the opening boost by hand, then everyone to the landing, then the old
room's start and its route, then the rest. Its least clock went from
12 to 24 seconds and room 2's from 12 to 22, so each route keeps a
quarter of its clock to spare. One check in `check_journey.py` looked
for the pyramid on room 2's first frame. The view now opens on the
homes, so it looks for the step under Alex's home instead. All 89
checks pass. `make lessons` still finds that Stella and Alex can't
finish room 3 alone, that Alex can't finish room 4 alone, and that
room 4 can't be finished without the static. `make deadends` finds
none in rooms 2 to 4.

## 88. Game 3's Narration

**Status:** DONE (2026-11-30). The words are drafts. The author asked
Claude to write them and will review them.

### What it is

The same narration as Games 1 and 2 (decision #28): pages of small
white text on black, in the same 3x5 font, ten letters to a row. 32K
leaves room to tell more, so Game 3 tells more in the same voice:

- **28 pages in 12 screens:** after the title's fire, before the first
  room of most stages, and after the epilogue. A screen is two or three
  pages of up to ten rows. Games 1 and 2 had a few rows a screen.
- **Rows appear one at a time,** a row every 24 frames (0.4 seconds),
  so a long page reads at a calm pace. Fire shows the rest of the page,
  and fire again turns it. After a screen's last page the game goes on.
- **The story only, the first time through.** The endless game has
  none, and the world turned over comes back without it, as Game 2's
  floors do.

### The voice

The author named the tone: wry and insightful, the way a narrator can
be fond of the characters and dry about them in the same line. The
text is mostly from inside the characters: Alex sceptical, Marcus
kind, Stella reaching, Flicker shy. Decision #21 still holds:
narration never explains how to play. What a character notices may
point the way ("Some ledges were too high for one. None were too high
for two."), as a thought, never as an instruction. If a line reads as
a tip, it should be cut.

### How it is built

- `tools/genstory.py` holds the words, wraps them at ten letters, and
  pre-draws each page as six planes of playfield bytes, as Game 2's
  `gentext.py` does. `make story` prints every page for review.
- **Banks 5 to 7** are the story banks. The same code and page tables
  sit at the same addresses in each (`STORYBANK`, three times), and the
  pages fill them in order. The 28 pages take about 7,500 bytes, so
  bank 7 keeps about 2,000 for the closing screen and sound.
- **A page owns the whole frame.** At the end of a frame's overscan
  work, bank 0 checks for a page (`FrameEnd`) and calls its bank
  (`StoryTramp`, $FFC0). The story bank waits out the overscan, draws a
  262-line frame of its own, and comes back. A page reads its number
  once, before its frame begins, so a frame always draws one page
  whole. It does not advance the frame counter, so the game's rhythm
  (who moves on which frame) is the same whether a page came first
  or not.
- **The text loop does nothing but text.** Game 2's kernel counted
  rows inside the text loop. When a page's bytes crossed a ROM page,
  the extra cycles pushed a line past its end, and a frame ran 263
  lines. Game 3 draws blank lines above, text, and blank lines below
  in three loops, so the text loop has time to spare. A page's first
  row shows at once, so no page is ever empty.
- **The harness skips it.** A page only waits for fire, so the solver
  and the route replays take it down as its first frame begins, check
  nothing on that frame, and let fire go after it as a player would.
  Six new checks play it in full: fire on the title begins it, the
  text is white on black with a row more every 24 frames, fire shows
  the rest and turns the page, the opening goes on after its last page,
  every frame is 262 lines, the endless game has none, and the story
  shows each screen once, in order, and none the second time. All 96
  checks pass.

## 89. Game 3's Sound, and the Lament as the Series' Theme

**Status:** DECIDED and DONE (2026-11-30). The author chose by ear
from rendered drafts, as for Game 2 (#58): C2 for the music, D and E
for the homecomings. F's three effects are in too, and easy to take
out.

### The series' theme

The author asked whether the music is consistent across the games, and
wanted something like a brand theme. It already is one: Game 1's
lament. Game 1 plays it alone, on one voice. Game 2 plays it note for
note with a bass under it (#58). The author's rule for Game 3: a new
tune is fine if the original is inside it. So the lament is the
series' sound mark, as the STELLA logo is its visual one (#28), and
every game keeps it recognisably:

- Game 1: the lament, alone, ending low and unresolved.
- Game 2: the lament held up by a second voice.
- Game 3: the lament, and then, where it used to stop, it climbs on and
  comes home.
- Game 4 (to decide then): a fuller resolution, both voices and a
  proper ending, as the logo blooms into colour.

The chip's limits help. Only a few notes are in tune with each other
(Eb, G, Ab, Bb, C, F), and every game uses the same ones on the same
two sounds, so the series has one voice.

### The drafts

Rendered from the two channels' settings frame by frame: A, the
lament with the world stuttering in it; B, the lament with Flicker's
octave shimmer; C, a new climbing tune; C2, C rebuilt to begin with
the lament itself; AB, A and B together; D, the homecoming with
Flicker; E, the last stage's homecoming; F, the static, Flicker's
jump and a gate.

### What it plays

- **The music, channel 1: "the journey" (C2).** Its first sixteen
  steps are the lament exactly. Where the lament sinks and stops, the
  journey climbs instead and comes home on Eb. Game 2's engine: a step
  every 16 frames (8 while the endless game's clock is low), each note
  struck loud for two frames and held soft.
- **Channel 0:** a low root under each four steps, as Game 2's bass,
  lent to an effect while one speaks.
- **Effects:** a jump is a rising tone pitched by who jumped (Game
  2's), and Flicker's flickers on and off a frame at a time. A landing
  is Game 2's thump. A home reached is its owner's note: Marcus Eb,
  Stella G, Alex Bb, and Flicker high C. The static sending someone
  back is a burst of noise. A switch stood on plays two notes up.
  Jumps and landings give way to anything else in the same frame.
- **The homecoming (D and E):** each character in the cast has a
  slot, low to high: its note if it has a home in the room, a rest if
  it does not, then low Eb under high Eb, fading. In the last stage
  Flicker stays holding the door, so its slot is a rest: the four-note
  homecoming the player has heard since room 5, with one note missing.
- **Quiet:** the title, the narration and the score.

### How it is built

- `src/sound.asm`, in bank 7 after its narration pages. Bank 0 calls
  it through `SoundTramp` ($FFEA), last thing in vertical blank. It
  reads RAM and writes the six audio registers.
- **Only when there is time.** It takes about 205 cycles a frame, 278
  at most. On the heaviest frames, four characters and Flicker's
  stack, vertical blank had less than that to spare, and frames ran
  263 lines. So it runs only when the timer has 7 ticks left (its
  worst, plus the drawing bank's way in). On the heaviest room it sits
  out 4.6% of frames. A skipped frame changes nothing that sounds:
  the music counts its steps by the frame counter, not by its calls,
  and events are found by comparing with last frame's values, so the
  next frame catches up.
- **RAM:** eight Superchip bytes (76-83).
- **Checks:** eleven new ones read the audio registers frame by frame.
  The journey begins with the lament; channel 1 plays it in order on a
  pure tone; the bass is under it; each jump is its jumper's pitch and
  Flicker's flickers; each arrival is its owner's note; the static is
  noise; a gate is G then high Eb; room 5's homecoming is Marcus,
  Stella, Alex, Flicker and the chord; the last stage's has a rest
  for Flicker; the narration and the score are quiet. Writing them
  found two faults: Flicker's jump was silent on every frame, and the
  first frame of play heard the held character land. All 107 checks
  pass.

The drafts are a model of the TIA, not an emulation. The notes and the
rhythm are right. The buzz of a real chip and a television's speaker
are for Stella and hardware.


## 90. The Menu Grows With the Cartridge, and Notices

**Status:** DECIDED (2026-12-01). Game 2's menu is built, and Game
3's.

**Question:** Many people play these games on emulators, where the
console's switches are keys few people know. Should Games 2 and 3 have
a simple menu on the title (sound, just reading the narration, and so
on)? Should Game 1 get one too, for consistency? The author's rule:
the cartridge's size is the only limit. If 4K can't fit something,
that is fine; it should not be left out for a reason of style.

**This revisits #22.** #22 already set the growth: Game 1 switches,
Game 2 a title screen still driven by switches, Game 3 the first menu
you move through, Game 4 full settings. It kept Game 1 to switches
partly for the look of a 4K game. The reason now is only room: Game 1
has 13 bytes free, and a menu needs hundreds. So Game 1 has no menu
because 4K had no room for one, which is the story the series tells.

### What each game gets

- **Game 1:** the switches. Its manual gets the settings table and the
  story section (below).
- **Game 2:** a small menu, "the choices": push the stick on the title.
  Three rows: the game (one player, two players, endless with one,
  endless with two, or just reading), the sound (on or off), and the
  clock (as the left difficulty switch has it, or the other way). Fire
  begins. The switches still work, and RESET keeps every choice, as it
  keeps the game.
- **Game 3:** a larger menu. The game (the story, the endless game, or
  just reading), the sound (on, no music, or off), and the words (the
  narration on or off). Its just reading scrolls (below).
- **Game 4:** full settings.

### The menu notices

The menus break the fourth wall, once a game, as the eyes did (#23):
the characters notice the menu the way they notice the world growing.
Rules: one line a game; a character's thought, never a wink about the
people who made it; and #21 still holds (thoughts, not instructions).
Game 1 says nothing. It has no menu, and its silence sets up the rest.

- **Game 2:** CHOICES. NOBODY MENTIONED CHOICES. (the author's pick)
- **Game 3:** THE MENU HAS GROWN. SO HAS EVERYONE ELSE.
- **Game 4 (draft):** ALL OF IT CAN BE SET NOW. EVEN THE QUIET.

The line sits on the menu page itself, above the rows. The manual says
it plainly: the menu grows from game to game as the cartridge does.

### Just reading

The author's idea: the narration screens almost tell the story on
their own, so there should be a way to read them as one.

- **Every manual gets a section of the narration in order,** inside
  the spoilers, since it gives the story away.
- **Games 2 and 3 can just read:** a choice on the menu shows the
  narration alone, and comes back to the title after the last page. No
  floor or room is played. The way it reads grows too, as one more
  sign the world is bigger (the author's idea): Game 1 shows a screen
  at a time, Game 2 turns pages with fire, and Game 3 scrolls, every
  page rising up the screen in turn like a film's credits, fire for the
  next page now.
- **Game 1:** the manual only.
- **Game 4, later:** perhaps revisiting the earlier games, or memories
  (short scenes from them). Parked.

### The eyes

#23 stands: no narration about the eyes. Game 2's manual gets #23's one
quiet line, "They can see each other now."

### How Game 2's is built

- **The page is put together each frame.** `MenuKernel` draws eight
  rows: the thought (CHOICES. twice is one row), a gap, and the three
  settings. Before each row it points the six playfield planes at that
  row's pieces. `tools/gentext.py` draws each of the 13 rows once and
  keeps each five-line piece of a plane only once, 300 bytes in all.
  The pieces sit in bank 1's last page, so one high byte serves every
  pointer. The first plane is only ever blank or the marker (every
  row's first letter is blank), so the marked row costs nothing to
  draw.
- **RAM:** one byte, `Choices` ($F7): the sound off, the clock the
  other way, just reading. It rides through RESET in Y beside Mode's
  two bits. The stick's last state, the chosen row and the kernel's
  row use physics scratch, unused on the title.
- **Bank 0:** 14 bytes (Choices from Y, RESET keeping it, and the
  clock read as the switch or the other way). 1 byte is left.
- **Bank 1:** the menu's code and rows. It was paid for by one frame
  top for the four bank 1 screens, one fire handler for the title and
  the menu, and two small tables in the last bytes after the rows.
  10 bytes are left.
- **Changing screens.** Each bank 1 screen's last lines go straight to
  the next screen. Every cycle there writes the next VSYNC later, and
  going through the shared dispatcher made the title's last frame
  before the waking 263 lines. The narration's way out to the next
  floor had about two cycles to spare: the first try at a way back to
  the title after just reading cost five and made a frame in twelve
  263 lines; a branch on the carry of the compare already there costs
  two. The shared frame top calls in with VSYNC already written, so
  its first WSYNC comes six cycles later; the screens bank 0 hands
  over (title, narration, score), whose VSYNC can come at cycle 69,
  sync that line themselves.
- **The soak** (random input) no longer pushes the stick on the title
  or the choices: the choices changed the game under the checks that
  count players. The choices have their own checks.
- **Checks:** 13 new ones in `tools/headless.py` (`the_choices`): the
  stick opens the page; its rows; the game's five steps and back; the
  sound and clock rows; RESET keeps the choices; fire begins; the
  clock either way; the sound off in play; just reading pages 1 to 11
  and returns to the title with no floor; SELECT leaves just reading;
  and every frame is 262 lines. `tools/check_levels.py` now leaves
  local labels out of its table bounds: a bank 1 local label had
  landed inside a bank 0 table's range.

### How Game 3's is built

- **A frame of bank 7's.** The narration's frames are already the
  story banks' own (#88): bank 0 hands a frame over when StoryR is a
  page. The choices are one more page number, `MENU_PAGE` (after the
  last), whose bank is 7. Bank 7's entry (`Bank7Entry`, at the address
  bank 0 jumps to) sends it to `MenuFrame`, in `src/menu.asm`, and
  every other page to the narration as before.
- **The rows** are put together each frame as Game 2's: nine of them,
  the five-row thought, a gap and the three settings, from pieces
  `tools/genstory.py` draws once each and appends to bank 7's pages.
  Each plane's pieces sit in one page. The thought starts in the first
  column, so that plane has its own table too.
- **Just reading scrolls.** Bank 0 does it (`Reading`, from
  `FrameEnd`), because the pages are in three banks and only bank 0
  chooses which one draws: a page starts with one line showing at the
  bottom and rises a double line a frame until it is gone past the
  top, then the next page, in whichever bank. Fire: the next page now.
  The story kernel gained a first line (`TextStart`) and skips a blank
  stretch of none, so a page can be cut off at either edge; it takes
  its lines from bank 0 when reading. `PageLen` (each page's double
  lines) is a new bank 0 table.
- **The words off** is decided in one place: `FrameEnd` drops any page
  the story asks for, so the story asks as it always did.
- **The sound:** no music keeps the effects and the homecoming; off is
  silence (`src/sound.asm`).
- **RAM:** Superchip bytes 84-96: the choices, the row, the stick, the
  scroll, and the nine rows. The choices ride RESET in Y beside Mode's
  bit 7 (`KeepY`).
- **Room:** bank 0 has 3 bytes left, banks 5 and 6 about 75 each, bank
  7 436 (the closing screen's room, about 1,400 before).
- **Checks:** 13 new ones in `tools/check_journey.py`: the stick opens
  the page and its rows are right, white on black; the game, sound and
  words rows step; RESET keeps them; up from the top is the title; the
  words off begins the story with no page; no music leaves channel 1
  silent and the effects sounding; off is silence; just reading rises
  a double line a frame, goes through every page in all three banks
  and back to the title, quiet and 262 lines; fire turns to the next
  page. All 120 pass.

## 91. Game 3's Sky: Game 2's Dawn, Faltering

**Status:** DECIDED (2026-12-01). Built.

**Question:** The author noticed that Game 1's sky is black, Game 2's
is a grey gradient, and Game 3 had gone back to black. Every room had
the same flat sky: black above, dark grey below. Should Game 3 keep
Game 2's gradient? Full colour is Game 4's.

**Decision: keep it, and let it tell Game 3's story.**

- **The opening is Game 2's last picture** (#15), so its sky is now
  Game 2's last sky, band for band: Act 4's ramp, the summit, the hour
  before dawn (#57).
- **The dawn holds, then falters.** For the first three stages the
  light stays where Game 2 left it. From the stutter on, as the world
  starts to fail, it pulls back down towards the horizon a stage at a
  time: Act 3's ramp, Act 2's, Act 1's, then dimmer than Game 2 ever
  was, until the last stage is nearly black. Game 2's sky said how
  high you were. Game 3's says how much of the world is left.
- **Tall rooms show it.** Each ramp is the bottom screen's twelve
  bands, and a tall room's sky above is black, so climbing a room
  climbs into the dark, and the view's scroll shows the light change.
- **The series:** Game 1 black, Game 2 a dawn coming, Game 3 the dawn
  failing, Game 4 colour. Black at Game 3's end now means something.

**How.** Every room already had its own 32-band sky in ROM, but a
drawing block (four versions of a playfield, which rooms share) held
one, so rooms that shared a block had to share a sky. Now a block
holds a sky for each version, 32 bytes each, a page and a half on,
and the sky pointer's low byte is the version's PF1 pointer's (RoomPtrs
stores it twice): no new code in bank 0. The skies come from
`DAWN` and `stage_of` in `tools/genroom.py`, for the game only (the
prototypes keep each room's own). A block's skies run to its end, so
the block a drawing bank ends on costs the most; bank 2 now ends on
the block with the fewest versions (rooms 10 and 13). Bank 2 has 16
bytes left, bank 3 106.

**Readability.** Lumas 0-8, as Game 2's; A stays the platforms' (#27).
As in Game 2, Stella's luma (8) meets the brightest bands at the
horizon; colour tells her apart, and the last stages' skies are dark.

### The teases

Game 1 ends with the next game's newcomer under the run's number: the
blue square, Marcus (#15). Game 2 ends without one. Its last picture
carries straight on into Game 3's opening, but nothing on its score
screen points forward. A pattern for all three, each under the number:

- **Game 1:** the blue square (Marcus), breathing. Done.
- **Game 2:** a small dot that is there every other frame: Flicker,
  Game 3's newcomer, whose nature is the flicker. Built (the author
  chose Flicker over the tall room): two playfield pixels in Flicker's
  colour ($66), mirrored to the middle, 16 lines under the story's
  number, on odd frames; none under the endless game's. Room came from
  one narration height table instead of two (13 bytes), shorter fire
  checks (6), and two smaller trims; bank 1 has 22 bytes left. Moving
  bank 1's silence from its entry to after VSYNC gave every frame bank
  0 hands over 8 cycles: the last frame of an endless run had 6 to
  spare and the move of a few routines took them. Two checks
  (`flickers_dot`). In release candidate 3, with the choices.
- **Game 3:** a sliver of colour: a few bands of a real hue under the
  number on the closing screen, the first colour in the series that
  belongs to nobody (#27), and Game 4's world. Built (2026-12-01):
  turquoise (hue A: Marcus has blue, Alex green), eight lines from $A2
  to $AA, brighter at the bottom like a horizon, 16 lines under the
  story's number and as wide as its three digits (PF2, mirrored).
  Around the number the static falls, the kickoff's glimpse of Game 4
  (`DESIGN-KICKOFF.md`): the corruption's gold specks, every one moving
  the same way, a line every 4 frames, the in-game static's 15 a
  second. Two lines tall, a row every 4 lines, from a 64-row table
  repeated so a row number never wraps mid-screen. The endless game's
  score keeps neither. Room: the score's frame moved to bank 7
  (`closing.asm`), its number still drawn by bank 0 through two
  tramps that use bytes bank 0 already had spare in its own (the
  `ds 6` a bank switch skips). Bank 0 went from 3 bytes free to 132,
  for two players; bank 7 has 14. Checks: the static falls, the
  sliver's place and hue, both tables in one page, 262 lines.

The tall room was the other candidate for Game 2's tease. Flicker is
the stronger one: each game's tease is then the next thing that
arrives (a friend, a friend, then the light).

## 92. Game 3's Title: the Mark

**Status:** DECIDED and DONE (2026-12-01). The author asked to finish
Game 3; the wordmark was the first of the three pieces left.

**What it is.** Decision #28's title: the big STELLA, lit in the grey
ramp, with the game's word, JOURNEY, set small and white beneath it,
and Stella standing under them. The same five zones as Games 1 and 2,
so the mark sits in the same place on the screen in all three. The sky
is the summit's, as the opening's is (#91): black above, a dark band
behind the mark, the horizon's grey under it. The endless game's title
is ember all over, as in Games 1 and 2.

**What changed.** Until now Game 3's title was the opening's first
picture, held (#76), because the mark needed a text kernel it did not
have. The title is its own screen now. The opening's picture is still
held behind it, and fire still gives the story's first words and then
that picture, held a second before the room grows, so the opening is
as it was. SELECT, RESET, the choices and just reading work as before.

**How.** The title's frame is drawn in bank 4, after the rules. Bank 0
calls it through DrawTramp with X = 4 in place of the room's drawing
bank while the title is up, and it keeps DrawFrame's word: it waits out
vertical blank, draws 193 lines, and comes back with overscan begun.
The mark's lines are Game 2's fixed-cycle feed; the word's planes come
from `tools/genstory.py` (`src/titleword.inc`).

**What it costs, and what it leaves.** 385 bytes of bank 4, which now
has 95 left, and 7 of bank 0 (125 left). Banks 1 and 4 hold the same
rules code, so the rules can now grow by 95 bytes at most in both.
That matters for two players, the next piece: if they need more, the
title moves, or the cartridge finds room elsewhere.

**Checks.** The mark's 112 lines in the ramp and its width, the word in
white and centred, Stella under it, the sky, the title's tables in one
page, and every title frame 262 lines.

## 93. Game 3's Two Players

**Status:** DECIDED and DONE (2026-12-01). The second of the three
pieces left in Game 3. The author chose to keep Game 3 at 32K F4SC, a
cartridge Atari itself sold (Fatal Run, 1990), and not go to 64K, which
is homebrew only and only more memory: the series' hardware arc stays
4K, 8K, 32K with the Superchip, then ARM.

**What it is.** DESIGN-KICKOFF's "Two players share one view", with
Game 2's controls:

- SELECT on the title steps through Game 2's four: one player, two,
  the endless game with one, and with two. With two, Alex stands beside
  Stella on the title, as on Game 2's. The choices list the same four
  and JUST READ.
- The first player starts holding Stella and the second Alex, each on
  their own joystick.
- The view holds both held characters: it follows the point halfway
  between them. With one held, it follows that one; with nobody held,
  it stays.
- DOWN and fire takes the next character in view that neither player
  holds. With none, the player lets go and holds nobody, and the
  stick does nothing until DOWN and fire takes one again. Letting go
  is what makes every one-player route playable by two: a climb only
  one shape can make never pins the pair. (With one player, DOWN and
  fire is Game 2's, as before: the next one, wherever it is.)
- In Flicker's stack, if both players hold a member, the lower one
  walks it (settled by the author on 2026-11-28). Either can jump.
- Each player's character moves on that player's turn, every other
  frame, two frames' worth at a time (below). Walking and jumping are
  as fast as with one player.
- A gate taken by one player leaves the other's character behind in
  the room left, and that player lets go.

**Not done, on purpose.** The kickoff said the view stops when the two
are a screen apart and whoever is ahead waits at its edge. That needs
the rules to hold a character back from the edge of the view, which
the bytes left would not pay for. The view goes halfway instead, so
two players far apart can each be off screen; letting go, or DOWN and
fire, brings the view back to one.

**What the player gives up, said plainly** (the author asked for it in
the manual and here, 2026-12-02). Two players cost two things, and
`MANUAL.md` says both under TWO PLAYERS ("What two players gave up")
and again in its QUESTIONS AND ANSWERS:

- **Turns.** Each held character moves every other frame, two frames'
  worth at a time. Speed, jump height and landings are the same as with
  one player; the motion is less smooth. The cause is time in the
  frame, not bytes (below).
- **No holding together.** The view goes halfway and does not stop the
  players a screen apart, so one can be off screen. The cause is bytes.

One player gives up nothing. Both are the price of staying at 32K
F4SC with no coprocessor: an ARM cartridge would have the time and the
room, and the series keeps that for Game 4.

**How.** The second player is the first, swapped: ReadInput reads a
stick and a button its caller sets, and the second player's turn runs
it with that player's held character and FirePrev swapped in from the
Superchip (SwapPlayer). The first player's character stays in Active,
so most of what reads it is unchanged; the eyes, the lamps, the sprites
and the view also look at the second's.

**Time, which was the hard part.** Game 3's frame was already full:
on its heaviest frames (the static room, four characters, the world
turned over) vertical blank had under a line to spare and overscan 4
cycles. Two players walking, jumping and landing at once is far more
than that. What makes it fit:

- The players take turns, a frame each, and walk two frames' worth on
  their turn (WalkSpeed). Overscan has room for one walker a frame.
- With two players, physics runs as if nobody held anyone: each
  character every other frame, two frames' worth, as the engine
  already does for characters nobody holds (#64). Two characters in
  the air on the same frame was more than overscan holds.
- On a two-player frame that is still too heavy, the static's check
  and the lamps wait a frame (LATE_TICKS). A frame late to send
  someone back or light a lamp is not seen.
- The view waits a frame on vertical blank's heaviest frames, as the
  sound already did (CAM_TICKS).
- One player pays almost nothing: the drawing clears the players and
  the playfield before overscan's timer starts instead of after
  (overscan's wait now ends at cycle 58 of its line, still mid-line),
  and the first player's button is read in vertical blank.

In the static room, both ways up, one player's frames have about 8
cycles of overscan to spare, and two players' about 20.

**Where the bytes came from.** Bank 4 had 95 bytes after the title.
Every room with a gate has its rules in bank 4, so the gates' code
(GateCheck and ChangeRoom, 318 bytes) is in bank 4 alone, and the
title moved to bank 1 in its place, beside its input (TitleInput),
which only runs on the title, whose room's rules are bank 1's.
`tools/genroom.py` fails the build if a gated room ever lands in bank
1. Bank 4 now has about 400 bytes, bank 1 about 150. The narration's
pages no longer fill banks 5, 6 and 7 strictly in order: banks 5 and 6
take the fullest set that fits (each page's bank is looked up anyway),
which gave bank 7 room for the choices' new rows.

**Checks.** SELECT's four and Alex on the title; the choices' five;
both sticks at once; the second's jump; taking, passing over the
other's, letting go and taking again; a gate gone through by the
second player; and random two-player play in the static room with all
four, each way up, every frame 262 lines.

## 94. Game 3's Manual, and Questions and Answers

**Status:** DECIDED and DONE (2026-12-02). The last of the three
pieces left in Game 3 (#92, #93).

**What it is.** `games/03-stellas-journey/MANUAL.md`, in Games 1 and
2's form and order (#59): the world, the cast, getting started, how a
room works, the story game, the sky, the music, endless, two players,
the choices, settings and switches, tips, about this cartridge, and
behind a spoiler page, Behind the Design, the story and the
walkthrough. New for this game: "How a Room Works" covers tall rooms,
bodies, the static, riding Flicker, and gates and switches; "Made the
32K Way" says what the cartridge adds (eight banks and the Superchip,
no processor of its own).

**Two new sections.** The author asked for the two-player compromise
(#93) to be told to players, in a section of its own and in a
troubleshooting guide:

- **"What two players gave up,"** under TWO PLAYERS: the turns and the
  view, what each costs the player (smoothness; nothing about speed or
  where a jump lands) and why (the frame's time, and the bytes, at 32K
  with no coprocessor).
- **"Questions and Answers,"** the series' first: in play (sent back by
  the static, a gate that won't open, someone gone through a gate,
  stuck with no restart, the shimmer, the static's speed), two players
  (the turns, one player off screen, letting go, a joystick that does
  nothing, two players in one stack), and on an emulator or a console
  (F4SC, flash cartridges, NTSC, the second player's keys in Stella,
  the sound and words choices). Each answer says why, not only what to
  do.

The static's note is there because #63 asked for the static to be
watched by someone sensitive to flicker before it ships. The manual
says what it does (a pattern that changes 15 times a second, at one
brightness) and leaves the judgement to the player. The watching is
still to do.

**Walkthrough.** Written from the room records (#73 to #87) and the
solver's routes. Where a route could go more than one way (who holds a
switch, the order home), it says only what the room requires.

**Pictures.** `make manual` (`tools/manual_pictures.py`) draws 29
real frames into `manual/pictures`: the title and its two other looks,
the choices, a page of the story, the opening, each stage's start
(after the view comes down) and its homes (as the view holds on them),
each played to on the solver's routes in the cartridge, the world
turned over, and the closing screen. A stage's start is drawn from a
copy of the console's state, and the console goes back to where the
route begins, so a picture can't change the route.

**Not done.** The booklet (`manual/manual.html`, as Games 1 and 2
have) and the landing page's link wait for a release candidate. Games
1 and 2's manuals have no Questions and Answers yet. Game 3 still has
no clock on the left difficulty switch, which Games 1 and 2 have, so
the manual lists both difficulty switches as unused. (All three were
done the same day: #95, and the booklet and the Questions and Answers
for Games 1 and 2 with it.)

## 95. Game 3's Story Clock

**Status:** DONE (2026-12-02). The last of Game 2's features Game 3
lacked. Games 1 and 2 both put a clock on the story with the left
difficulty switch (#32's amendment), and Game 3's manual had to list
both difficulty switches as unused.

### What it does

- **The left difficulty switch at A gives each story stage a minute.**
  A stage is a room or two rooms joined by a gate, as in the endless
  game. The switch is read as a stage begins, as Game 2 reads it, so
  flipping it mid-stage changes the next one. At B there is no clock.
- **The last sixteen seconds** pulse the sky ember and double the
  tune's speed, the endless game's signals, already in the code for
  any stage clock.
- **At zero the stage starts over** from its first room, everyone at
  their start, with no narration this time. The run's time keeps
  counting. This is also the only restart a stage has, which the
  manual's Questions and Answers now says.

### Why a minute, the same for every stage

Game 1's story clock is a minute a room and Game 2's is 45 seconds a
floor. Game 3's endless game gives each stage its own least (12 to 48
seconds), and the story should have done the same, at the endless
game's first clock or the stage's own if longer. That needs the stage
found from its room and a comparison, about 60 bytes of bank 0, which
had 41. A flat minute fits in 40: it is more than any stage's least,
so every solver route keeps well over a quarter of it spare (the
slowest, room 5, takes 23 seconds). Bank 0 now has 1 byte free.

### How

- `RoomJob` (bank 0): a story stage's start remembers its first room in
  `StageW` (the endless game's "last stage", unused in the story) and
  sets `ClockW` from the switch. `JOB_OUT` in the story is no longer
  the score: it greys the room left and sets up the stage's first room
  again, skipping the narration.
- The first stage's clock is set where fire begins the story, on the
  title (`TitleInput`, bank 1) and on the choices (`MenuBegin`, bank 7),
  because room 1 is set up for the title before the switch can be
  read for play.
- **The rules sit out a frame with a job waiting.** The clock runs out
  in VSYNC, so its job comes back after a full frame of rules, and the
  room's setting up runs on top of them. In the checks that still fits
  in 262 lines, but overscan with two players has no ticks to spare at
  worst, so `OverscanJobs` now returns at once when `JobR` is set, as
  a frame that changes room otherwise does. 5 bytes in each rules bank.
- **The harness models the difficulty switches.** `tools/vcs.py` held
  `SWCHB` at $FF, both switches at A, which nothing noticed while
  Game 3 read neither. It now leaves them at B, as a console usually
  is, with `left_a` to set the left one.

### Checks

Ten new, 150 in all: no clock at B; a minute at A, from the title
and from the choices; a second every 64 frames; the ember in the last
sixteen; at zero, room 1 again with everyone back, no ember, no words,
and the run's time still counting; run out in a gated pair's second
room and the stage starts in its first, everyone in it; and the
switch to B mid-stage leaving the next stage with no clock; and every
frame of it 262 lines.

### Not done

- A clock row on the choices, which Game 2 has (#90). Bank 7 has the
  room; the menu's text and its rows would need it too.

## 96. Game 1's Endless Game: SELECT Is the Player's Choice

**Status:** DECIDED and DONE (2026-12-02). Found while writing Game 1's
Questions and Answers (#94's follow-up).

SELECT during play reloads the room (`LoadLevel`). In the endless game
that gives the same room back with the clock it began with (45 less
two per room survived, never under 12), and the count of rooms
survived, the only score, is untouched. So a player can retry a room
for free, and a run lasts until they let a clock reach zero.

**Kept, and documented, not fixed.** The author: this is a user
choice. It gives the endless game two ways to play, which the manual
now names under THE ENDLESS GAME, "Two ways to play it":

- **The real challenge:** never press SELECT. The clock is a life, and
  a mistake's lost seconds are carried to the end of the room. It
  tests recovering from mistakes.
- **Practice:** press SELECT when a room goes wrong. The clock is the
  time for one clean try, which still bites as it shrinks to 12
  seconds. It tests knowing the rooms, and teaches them.

Players comparing numbers should say which way they played. The story
game needs no such note: its score is the journey's time, which keeps
counting through a restart, so SELECT costs what it should there.

Games 2 and 3 have no restart button (their stage starts over only
when the story's clock runs out, #32's amendment and #95), so the
choice is Game 1's alone, a small part of what 4K and the console's
own switches made it.

## 97. SELECT Starts a Story Stage Over, in Games 2 and 3

**Status:** DONE (2026-12-02). Follows #96, which found Game 1's
SELECT restart and kept it.

**The question.** Should Games 2 and 3 get Game 1's SELECT restart?
The case for: the same switch doing the same thing across the series,
kinder to players, a 2600 convention, and Game 3's "no restart for one
room" was a listed limit. The case against: in an endless game a free
restart turns the clock from a life into a practice limit (#96), and
the later, roomier games would be more forgiving than the first (#32's
amendment). Game 2 being at release candidate 3 was ruled out as a
reason by the author.

**Decided: in the story game only.** The story's score is the
journey's time, which keeps counting through a restart, so a restart
costs what it should, as in Game 1's story. The endless game ignores
SELECT in both, so its score keeps one meaning; the free retry stays
Game 1's alone, as #96 documents.

### Game 3

SELECT asks bank 0's `JOB_OUT`, which #95 made "the story's stage
again" (the stage's first room, everyone at their start, no words, the
clock read from the switch again). Once a press, in `SelR`'s bit 7 as
the title keeps it; not on the title, in the opening, in a hold on the
homes or in the glow.

It lives in bank 7, at the start of the sound (`UpdateSound`), in
vertical blank. It was in the rules first, at the top of
`OverscanJobs`, and the checks found its 17 cycles made the heaviest
two-player frame 263 lines: overscan has no tick spare there. The
sound runs only when vertical blank has time (`SOUND_TICKS`, whose 448
cycles cover its 278, SELECT's 35 and DrawFrame's 70), and a job set
before the rules has them sit the frame out (#95). The rules' version
had also pushed the title's tables across a page; `title.asm` now
starts them on the next page whenever they would cross.

Seven checks: held, room 1 begins again once, everyone back, no words,
no clock; the time still counting; pressed again, again; in a pair's
second room, the stage from its first; not in the glow; every frame
262 lines; and the endless game: nothing, the clock running on.

### Game 2

The clock's own restart was already there: `STATE_LOAD`, which the
next frame's vertical blank turns into `LoadFloor`. SELECT sets it.
Bank 0 had 1 byte free, so the test rides on the annex's sound job
(`SoundJob`, before `UpdateSound`), the one call into bank 1 on every
frame of play; it checks `State` is play, because the completion beat
calls the same job. 20 bytes, and no RAM: with no byte to spare for a
press, a held SELECT sets the floor up again every other frame, and
everyone waits at the start until it is let go. `make headless` checks
the story (through `STATE_LOAD`, the same floor, Stella back, the
time counting) and the endless game (nothing, the clock running on).

### Documented

Both manuals and booklets: a row in SETTINGS AND SWITCHES, and the
answer to "I'm stuck" is now yes, in the story game. Game 3's README
drops "no restart for one room" from its known limits.

## 98. Game 2 v1.0-rc3

**Status:** DONE (2026-12-02). The author asked for a new release
candidate once SELECT's restart (#97) was in.

`downloads/stella-was-together-v1.0-rc3.bin` replaces rc2 on the
series page, the play page (its download and the browser player) and
the repository README; `downloads/` keeps one ROM a game, and rc2
stays in git history. It is the build of the committed source, byte
for byte, with `make` (the floor proofs) and `make headless` passing.

What rc3 has over rc2: the choices and the menu's thought (#90),
Flicker's dot under the story's number (#91), the Questions and
Answers in the manual (#94's follow-up), and SELECT starting a story
floor over (#97). The play page already described the choices while it
still served rc2; it now serves the ROM it describes, and its keys
line names SELECT's restart.

Not done, as for rc2: a hand check on hardware or by a second person,
and no git tag or GitHub release (Game 2 has had neither).

## 99. Game 4: They Learn to Move Themselves

**Status:** DECIDED (2026-12-02). The ending of Game 4, and of the
series. Games 1 to 3 are feature complete and with playtesters; Game 4
begins.

### The question

The brief ends on transcendence: the shapes learn they are in a game,
find Flicker among the echoes, and go on "in the minds of those who
played their game". The author asked what that means in play: do the
characters gain intelligence, or are they absorbed?

**Options:**
- A) **The brief as written.** Awareness is told, not played; nothing
  changes in how the game works.
- B) **Absorbed, or merged into one.** Against the series: four games
  argued that each different shape matters (#18, #30, #33), and a merge
  undoes it. Whatever *Thomas Was Alone* does, ours comes from our own
  threads (#6).
- C) **They learn to move themselves.**

**Decided: C.** In every game so far nobody moved unless the player
held them: Game 3 even says so in its rules (#64, "nobody held moves
every other frame"). In Game 4 the ones nobody holds begin to help,
then to choose, and in the last room the player lets go of the stick
and the four finish it alone. Their eyes turn to the player (#23), the
lament resolves (#89), and the brief's last line closes the series.

### Why it fits

- **It is the series' own thread.** The awakening has been told in the
  eyes (#23), the menu's thoughts (#90) and the narration. Moving on
  their own is the last step, and the player sees it rather than reads
  it.
- **The proof rig becomes the story.** Every room in the series was
  proved by a solver (#14, #32, #70). On the ARM that solver can run in
  the cartridge, as the companions' minds. The tool that made the games
  honest becomes what the characters think with.
- **Flicker, transformed, not restored (#11).** Flicker blinked because
  the console could not draw four bodies every frame (#29). On the ARM
  it can be drawn steady: found between frames, and no longer blinking.
- **The ARM is the point.** The author felt an ARM cartridge was
  cheating when the console only drew what it was told. In this story
  that is what happens: a second mind arrives beside the 1977 one. The
  manual says plainly what the ARM does, as every manual has said what
  its cartridge is.

### What it means in play

- **A new verb, growing into the ending.** A character you let go
  repeats the last thing you did with them. Puzzles build on it (one
  player doing the work of two) until, in the last act, the companions
  work out what is needed themselves.
- **The last room plays itself** once the player lets go. The stick
  still works; letting go hands it over. Its route must be one the
  solver finds within the ARM's time.
- **The series' shape stays:** the story, the world turned over, the
  endless game on its shrinking clock, the score, SELECT's story
  restart (#97), RESET keeping the choices, two players, the choices
  with full settings (#22; the menu's thought, ALL OF IT CAN BE SET
  NOW. EVEN THE QUIET., #90).
- **Rooms:** about twelve, in seven acts (creative-brief.md): colour,
  memory (the earlier games' rooms, remembered in colour, #90's parked
  idea), Alex alone, the echoes, between frames, letting go, aware.

### Corrections to the brief

- "The 16K world" is 32K now (#84).
- "5+ characters": four playable, series-wide (#30). The echoes are
  scenery.
- "15-20 levels": about twelve, as the others have 10 or 11.
- The technical document's ARM (400+ MHz, several MB) was wrong. The
  standard Harmony/Melody board has an ARM7 at 70 MHz, 32 KB of flash
  and 8 KB of RAM (from memory; to confirm against the board's
  documentation). Bigger boards exist for the CDFJ+ format.

### How it will be tested

- **The author's Harmony cartridge** is the final word: copy the ROM to
  its SD card.
- **Stella 7.0** (installed) runs the Harmony's formats, DPC+ and
  CDF/CDFJ/CDFJ+, with "partial emulation of the ARM processor" (its
  documentation). It does not promise the ARM's timing, so a game that
  runs in Stella may still run too long on the cartridge: the Harmony
  checks that.
- **The browser player** (6502.ts 1.1.4, `site/player`) emulates the
  ARM for CDF versions 0 and 1, at 32K only. Whether it runs CDFJ is
  untested. If a first 32K test cartridge runs there, Game 4 keeps a
  play page like the others; if not, the page offers the download and
  says to use Stella or a Harmony.
- **The harness:** the series' Python model of the console (`vcs.py`)
  has no ARM. Either it learns enough of one to run the game's ARM code,
  or the game's C logic is also compiled for the computer and checked
  there, with the 6502 side checked in the model. To decide with the
  first prototype.

### Open

- The cartridge format: CDFJ (32K, the format most ARM homebrews use)
  or CDFJ+ (bigger). The browser test decides part of it.
- What home becomes when everything has colour (#31).
- Four players, and paddles, parked for Game 4 (#65).
- An endless game whose rooms the cartridge invents and proves itself,
  rejected for 4K (#13): possible on the ARM, if the solver fits.
- Contacting Bithell Games before production (#6).

## 100. Game 4's First Test Cartridge

**Status:** BUILT (2026-12-02), to be tried in Stella and on the
author's Harmony cartridge.

### What it is

`games/04-stella-was-aware/build/aware-test.bin`, 32K, CDFJ+ (driver
version 48). The ARM fills five data streams a line at a time: the
sky's colour (dusk blue to turquoise, a gold horizon, the bands
drifting), Stella's shape and colour, and Alex's shape and colour,
each shaded darker towards the bottom, with two eyes looking out
(#23). The joystick moves Stella. Nobody holds Alex: he follows her and
stops beside her, the first thing in the series that moves without
being held (#99). The 6502's kernel reads one byte from each stream on
every line.

### How it was built

- **The ARM compiler:** Homebrew's `arm-none-eabi-gcc` 16.2. It has no
  C library, so the ARM code links with `-nostdlib -lgcc`; a cartridge
  needs none.
- **The CDFJ+ framework:** AtariAge's forum, where the CDFJ framework
  is published, refuses automated downloads, so the template came from
  GitHub, `Aganarr/CDFJplus-template` (Gamax Software, 2026, with the
  driver; copyright Chris Walton, Fred Quimby, Darrell Spice Jr and
  John Champeau). It has no licence, so it stays out of this
  repository: the test project lives in the ignored `build/` folder,
  and so does its ROM, which carries the driver. Before Game 4 is
  published, the framework comes from its authors' own release with
  its terms, and the source that is ours goes in the repository.

### What it found

- **The browser player can't run CDFJ+.** 6502.ts 1.1.4 detects the
  ROM as plain F4 and crashes; told it is CDF, it refuses ("not a CDF
  image: missing signature"). It knows CDF versions 0 and 1 only.
  Game 4 will have no play page unless that changes; its page offers
  the download and points to Stella or a Harmony.
- **Stella 7.0 opens and draws it,** but its debugger scripts and
  snapshots could not be driven from here, and the screen could not be
  captured, so what it draws has not been looked at yet.
- **Not yet on the Harmony.**

## 101. Game 4 Starts at 32K CDFJ, and Moves to CDFJ+ Only if It Must

**Status:** DECIDED (2026-12-02).

**Why CDFJ first.** The play pages' emulator, 6502.ts 1.1.4, already
runs CDFJ at 32K, ARM included (checked in its source and in our
bundle, `site/player/worker.js`: the signature's version byte `J`). It
does not know CDFJ+, which is why #100's test ROM was refused. So a 32K
CDFJ Game 4 plays in Stella, on the Harmony and on its own play page,
with nothing new to build. It also fits the series: Game 3 is 32K, and
Game 4 is the same size with a second mind beside the console's.

**The budget.** 32K holds the 2K driver, the 6502's kernels, the ARM
code, about twelve rooms, the narration and the sound. Keep a running
table of each, as Game 3's README does for its banks, from the first
room on. The ARM can unpack what the 6502 never could, so rooms and
text can be stored packed.

**When to move to CDFJ+.** Only when a measured budget shows 32K cannot
hold the game as designed, after packing; not for convenience. Then,
in this order, to keep browser play:

1. **Add CDFJ+ to 6502.ts.** It is open source (MIT) and already has
   CDFJ's streams, fast fetch and ARM emulation; CDFJ+ is a larger ROM
   and different offsets. Build it into `site/player` and offer it
   upstream.
2. **Stella compiled to WebAssembly** (its libretro core), if the first
   proves harder than it looks. A much larger download.
3. **No play page:** the download, and Stella or a Harmony.

**Testing, whichever format:** Stella day to day; the Harmony as the
final word, since neither emulator promises the ARM's real speed.

**Needed first.** The official CDFJ framework (SpiceWare's driver and
template, with its terms), attached to the CDFJ tutorial on AtariAge,
which refuses automated downloads: the author downloads it. #100's
CDFJ+ test stays as it is, for the Stella and Harmony checks.


## 102. Game 4's Source, Build and Checks (Prototype 0)

**Status:** DONE (2026-12-02). The first prototype in
`games/04-stella-was-aware/DESIGN-KICKOFF.md`, which this decision also
starts.

### What it is

`src/proto0.asm` and `src/arm/proto0.c`: #100's test scene rebuilt as
32K CDFJ (#101) from source that is ours. A full-colour sky drawn a
line at a time, Stella moved by the stick, Alex following on his own.
`make` builds it and runs it in 6502.ts, the play pages' emulator:
every frame 262 lines, Alex trailing Stella when she walks.

### The driver

The author could not find the CDFJ framework on AtariAge: the forum's
attachments are gone. The driver is in Andrew Davie's *Cubix* on GitHub
(`cdfdriver20190317.bin`, the original CDFJ driver, copyright Chris
Walton, Fred Quimby and Darrell Spice Jr). It carries no licence we can
cite, so `tools/get_driver.sh` fetches it into the ignored `build/` at a
fixed commit and checks its SHA-256. Every CDFJ game ships this driver
inside its ROM; before Game 4 is published, ask its authors for their
terms, as #100 said of the framework.

Everything else is written for this game: the 6507's equates
(`src/cdfj.h`), the C side (`src/arm/cdfj.h`), the start-up code
(`src/arm/boot.S`) and the linker script (`src/arm/arm.ld`).

### What it found

- **The emulators run Thumb code only.** The compiler's divide helper
  (from `libgcc`) is ARM-mode code; Stella and 6502.ts stop on it
  ("ARM execution trapped: 3"). The real ARM would run it. The build
  now fails if any such helper is linked, and the C code divides with
  `udiv()` or not at all. #100's CDFJ+ test divides, so it will likely
  stop in Stella too.
- **No initialised variables.** The start-up code does not copy data;
  the first call to `main()` clears and sets everything. The linker
  script refuses a `.data` section, so this can't be forgotten.
- **The check tool** (`tools/run.mjs`) uses `site/player-src`'s copy of
  6502.ts, so what passes is what the play page will run. It fails on a
  frame that isn't 262 lines and on the ARM stopping (tested with a
  ROM broken on purpose).

### Costs

| | Used | Spare |
| --- | --- | --- |
| ARM code and data ($0800-$6FFF) | 628 bytes | 25,996 bytes |
| The 6507's bank 6 | 201 bytes | 3,895 bytes |
| Display data (4K) | 966 bytes | 3,130 bytes |

## 103. Down Is No Longer Fixed

**Status:** DECIDED (2026-12-02).

### The question

Games 1 to 3 share a pattern: the rooms with normal gravity, then the
world turned over for a second half. The author asked to break it for
the finale: mix everything, rooms tall and wide, gravity that changes,
the world more alive, to feel like *Thomas Was Alone* within the
Atari's screen.

### Decided

**Gravity is part of the world, not a half of the game.** Four kinds,
mixed through the seven acts of about twelve rooms:

1. **Sideways:** standing on a wall. Characters keep their shapes (Stella
   stays tall); only which way is down changes.
2. **Split:** some fall down and some fall up in the same room. Their
   eyes look towards their own down (#23), so the player can see who
   falls which way.
3. **On a clock:** down turns over after a while, with a flash first.
4. **Water:** a place where down points up; you float to its surface.

The flip of Games 1 to 3 becomes one thing the world does, not a
second half.

- **Rooms tall, wide, or both.** Wide means a feeling of space off to
  the left and right, not necessarily twice the screen. The playfield
  moves sideways in 4-pixel steps, so wide rooms get their own
  prototype, and are dropped if it fails.
- **Rooms reused turned or flipped.** A tall room on its side is a wide
  room with sideways gravity. The characters don't turn with it, so it
  is a new puzzle, and the solver proves each version.
- **Some rooms have two or more homes.**
- **The endless game:** a random room, in a random orientation, with a
  random gravity, on its clock, each proved before it is played (#99's
  open point).
- **Ice** (from the author's snow): slippery floors. Falling snow only
  if the drawing has objects to spare, which prototype 1 decides.
- **The homage stance (#6):** gravity belongs to places and time, never
  to one character who always falls up, so the idea stays ours.

### Music and narration

- **Music in tune.** The TIA alone has two voices whose pitches are
  out of tune. CDFJ adds three voices of digital music with true
  pitches and their own waveforms, mixed by the ARM; 6502.ts plays them
  too (checked in its source). The cost: the 6507 writes the volume
  register from the music on every line. The lament that has been
  unresolved since Game 1 (#89) can resolve in tune: like Flicker, the
  world can hold it now.
- **More narration.** 26K, with the ARM unpacking packed text, holds
  far more words than Games 1 to 3 had, drawn in colour.

Both get a prototype after the drawing and the rules.

## 104. The Sky Wakes Up, and the Rooms Remember

**Status:** DECIDED (2026-12-02), the author's ideas, to prove in the
prototypes.

### The background shows the awakening

*Changed by #106: the author tried the gradient in Stella and preferred
the bands. The sky stays banded and the time of day moves on instead:
day with clouds, dusk, night with stars. What follows is the first
plan, kept for the record.*

The ARM can set the background's colour on every line, so the sky
becomes a measure of how aware the four are:

1. **Bands**, the stepped colours of Games 1 to 3, at the start.
2. **True gradients**, as they understand more: the TIA has 8
   brightnesses per hue, and alternate lines between two of them make
   the steps finer.
3. **Speckles**, as they begin to move by themselves: points of colour
   drawn with the playfield, slow and drifting. Never fast or
   high-contrast, for players sensitive to flicker (the concern parked
   with Game 3's static).

Where walls and speckles share a line they share the playfield's
colour, so speckles keep to open sky. Prototype 1 draws all three
behind the four characters.

### Memories

The rooms of Games 1 to 3 are small: all of Game 1 is 4K. Their room
data, packed and unpacked by the ARM, can return as memories: glimpsed
in the act called Memory, drawn first as they were (one colour, the
old bands) and then washed into colour. The closing montage moves
through them in order, one alone, then together, the tall rooms, Game
4's colour, into the last room the four play themselves. A dozen
remembered rooms is an estimate of 1 to 3K packed, to measure in
prototype 7. The montage is paced, not flashed, for the same players.
The rooms come from the earlier games' own sources at build time, so
they are the real rooms, not copies drawn again.

## 105. Game 4, Prototype 1: Four Steady Bodies, and the Event Kernel

**Status:** DONE (2026-12-02). The prototype the kickoff called the
riskiest: `games/04-stella-was-aware/src/proto1.asm` and
`src/arm/proto1.c`, built and checked by `make` in that folder.

**Question.** Can Stella, Alex, Marcus and Flicker stand level on one
floor, each its own colour, each with eyes, none blinking? Game 3 could
not: two sprites, and characters at the same height took turns (#61).

**Answer: yes.** In 210 shuffled frames (everyone moving at random,
every overlap of heights), every character is drawn pixel for pixel as
the ARM meant it, on every frame, and every frame is 262 lines.

![The three skies](../games/04-stella-was-aware/art/proto1-skies.png)

### How

The TIA has two sprites and two missiles; each missile shares its
sprite's colour register.

- **Alex** (16 px) and **Flicker** (rounded) take a sprite each, on
  every line they are on.
- **Stella** and **Marcus** are plain 8 px blocks: a missile each, all
  frame.
- **Their eyes** need a sprite. For their two eye lines the ARM moves a
  free sprite to them: a strobe two lines before (or one, if that is
  all the room there is), HMOVE for the last pixels, then their eye row.
  If no sprite is free that frame, their eyes close: a blink, not a
  flicker. It happened twice in 210 shuffled frames.
- **Two characters on one colour register** on the same line: the
  colour changes mid-line, between them. Stella pairs with Alex's
  register or Flicker's, whichever leaves fewer lines where the pair
  touch.

### The event kernel

Every line is a list of writes the ARM chose, timed to the cycle
(`src/kernel.asm`, `src/arm/kernel.h`). A line starts with HMOVE and
three colours, then runs fragments of "wait, then write one byte to one
register", chained by CDFJ's fast jump: `JMP FASTJMP1` takes its target
from a stream, `LDA #DS0DATA` its byte from another. The ARM plans each
line: strobes first, then colour changes (the narrowest windows), then
each object's next picture, written once the beam has passed it.

`tools/calibrate.py` measures where writes land, and fails if it moves:
a colour write finishing at cycle s changes pixels from 3s - 68; a
sprite strobed at s is drawn from 3s - 63, a missile from 3s - 64. The
TIA's documented timing, to the pixel.

### Found on the way

1. **Alex drawn a pixel right.** The TIA draws a stretched sprite one
   pixel late, as Game 3 found (#67). Double-width sprites are aimed one
   left.
2. **A write for the next line must wait for the object to pass,** even
   on a line it doesn't draw: written before it, it draws that line too.
   Marcus's eyes showed on one line of two until this was fixed.
3. **A late strobe leaves no room after it.** A sprite moved far right
   is strobed late in its line; its new picture and size wouldn't fit
   after. Now a move takes two lines when they are free.
4. **The sky took Marcus's colour.** The gradient's top step was $84,
   his exactly, and he vanished into it. The sky now never takes a
   character's colour, and the checks say so (Game 3's rule, #27).
5. **The ARM's time.** The first version ran about 205,000 Thumb
   instructions a frame, planning all 192 lines alike. Most lines have
   nothing on them: a table of busy lines and a fast path for the rest
   brought it to about 62,000 (69,500 at worst). The checks count them
   (`tools/run.mjs --arm-count`) and fail above 90,000. Vertical blank
   on the Harmony should hold roughly 80,000 to 100,000: an estimate,
   to confirm on the cartridge. If it is tight, the rules move to
   overscan, which is idle.
6. **GCC's `-O2` upset the emulators' ARM cores.** Its Thumb prologues
   carry r11 in LR, legal on the chip, but 6502.ts's ARM core warns
   about it on every call, and Stella's may refuse it. The build keeps
   r8 to r11 out of use, and `tools/run.mjs` fails on any such warning.

### The sky (#104, then #106)

First built as #104 planned: bands, a true gradient, and the gradient
with speckles. The author preferred the bands; #106 replaces the other
two with the time of day.

### Costs

| | Used | Spare |
| --- | --- | --- |
| ARM code ($0800-$6FFF) | 7,052 bytes | 19,572 bytes |
| The 6507's bank 6 (the kernel's fragments) | 1,821 bytes | 2,275 bytes |
| The streams, busiest frame | 1,278 bytes | of 3,900 |
| The ARM's time, busiest frame | 69,548 instructions | budget 90,000 (split over two calls by #106) |
| ARM RAM | all but a few bytes of 1.5K | |

### Not yet

- **Two on one register touching.** If they share a register and touch,
  the colour change can't land between pixels it can't reach: a seam of
  up to 2 px. The pairing avoids it where it can; shuffling never
  produced it, but bodies that stand against each other will. To check
  when the rules arrive (prototype 3).
- **Walls.** The room is a floor of background colour. Walls are
  playfield, which shares its colour with the speckles (#104).
- **Seen in Stella and on the Harmony:** not yet. In Stella: open
  `build/proto1.bin`, F2 to start (Fn+F2 on a Mac laptop). The stick
  moves the held character (up and down too), fire changes who is held,
  SELECT (F1) changes the sky, the right difficulty switch at A (F7)
  shuffles everyone.

## 106. The Sky Stays Banded; Night Falls

**Status:** DECIDED and built (2026-12-02), in prototype 1.

**What the author found.** Prototype 1 in Stella "works pretty well".
The gradient felt wrong: alternate lines of two brightnesses read as
stripes, not a smooth sky. The bands of Games 1 to 3 are the look.

**Decided.** The sky stays banded all game, and the time of day moves
on instead, as the four wake: **day**, bands with clouds drifting;
**dusk**, warm bands, the clouds lit orange; **night**, dark bands and
stars turning slowly overhead. Things that move by themselves, in a
game about learning to. #104's gradient and speckles are dropped.

### How

- **Clouds are the background colour changed mid-line:** white at a
  cloud's left edge, the band's colour again at its right. Two writes a
  line, so a cloud is at least 24 px wide, and it sits behind
  everything, walls too. Its edges may land a cycle either way, which
  makes them soft. Three clouds, four rows of 4 lines each, narrower at
  the top and bottom, drift right at their own pace and come round at
  the edge.
- **A cloud's line is all or nothing.** On a line with a character, if
  either of its writes finds no room, the cloud is left off that line:
  a gap, never a cloud running to the edge. In 210 shuffled frames
  (everyone flying at random through the clouds) 123 cloud lines were
  left off, under one a frame.
- **First tried as playfield.** Clouds of playfield pixels, different
  on each half of the screen, need six writes on every line they are
  on; where a character was too, writes found no room and the clouds
  broke into stripes. The playfield is kept for the stars, and for
  walls later.
- **Stars are playfield dots,** 4 px by 2 lines, up to two to a pair of
  lines, turning right a dot every 64 frames.
- **The ARM now works twice a frame.** In overscan, once the picture is
  drawn: the rules, the plan, and the top of the next frame's lines. In
  vertical blank: the rest. The split falls where half the frame's work
  is done (a line with a character costs about ten empty ones, a
  cloud's line three). The busiest call is about 64,000 instructions,
  the mean 46,000; the checks fail above 75,000 a call.

![Day, dusk and night](../games/04-stella-was-aware/art/proto1-skies.png)

## 107. The Time of Day Runs on Time Played

**Status:** DECIDED and built (2026-12-02), in prototype 1.

**The author asked** for the world to feel more alive: day and night
going round as you play, set by how long you take rather than which room
you are in, with fades from day to night and night to morning. It never
changes a puzzle.

**Decided.** A clock counts the frames played, room or no room, story
or endless game. A cycle is three minutes: day (60 s), a fade to dusk
(10 s), dusk (15 s), a fade to night (10 s), night (50 s), a fade to
dawn (10 s), dawn (15 s), a fade back to day (10 s).

![A day, at 16 times the speed](../games/04-stella-was-aware/art/proto1-day.png)

### How a band fades

The TIA has no blending, so a band fades a brightness step at a time:
darker towards the middle of its fade, its hue changing at the darkest,
then brighter into its new colour, like a cross-fade through shadow.
The bands go one after another: from the top at nightfall, so the dark
comes down from above, and from the horizon at dawn, so the light comes
up. The clouds fade with the sky (white, orange at dusk, dark grey at
night, pink at dawn). Stars come out one by one as night falls, each at
its own moment, and go in one by one at dawn. Eleven band colours a
frame: nothing for the ARM.

**For trying it out** (prototype only): SELECT skips to the next fade;
the left difficulty switch at A (F5 in Stella) runs the clock 16 times
as fast, a whole day in 11 seconds.

### Found on the way

1. **A strobe took a colour change's cycles.** A sprite moving to a
   character's eyes was strobed on the line where two others sharing a
   colour register both began, and the colour change found no room. A
   sprite with a stretch of free lines is now moved on a line where no
   character is drawn, so its strobe competes with nothing.
2. **The seam, seen.** Two characters touching, sharing a colour
   register (here, because the other sprite was busy): the colour
   change can only land on every third pixel, so one pixel at the join
   takes the neighbour's colour. Closing the eyes instead would keep
   them closed for as long as the two stood there. The seam is
   accepted: at most 2 pixels a line, only at a join, and the checks
   count it apart from errors (4 pixels in 210 shuffled frames).

### Checks

The shuffled run now goes through a whole day (the clock at 16 times),
and every character is still exact in every frame. Two more: the top
band, sampled through a day, passes through day, dusk, black and dawn;
and it never jumps more than two brightness steps between samples.

## 108. Game 4, Prototype 2: No Wide Rooms

**Status:** DECIDED (2026-12-02). Prototype 2 measured, and dropped, as
the author allowed (#103: "if the wide room prototype fails, happy to
drop it").

**The question.** Can a room wider than the screen scroll sideways
under the four, as #103 hoped?

**The measurement.** A test build of prototype 1 drew a room twice the
screen's width behind the shuffled four: walls and platforms of
playfield, scrolling a block every 8 frames. A scrolled view is
different on its left and right halves, so every line needs six
playfield writes, and a line has room for about six writes in all
(#105: 8 cycles each, between cycles 26 and 70). Characters on the line
need their colour changes too. Result, in 210 shuffled frames:
characters drawn wrong in 172; 1,657 writes late; the streams 3,751
bytes of 3,900; the ARM up to 360,000 instructions in a call.

**Decided.**

- **No sideways scrolling.** Rooms are mirrored, as in Game 3 (#20,
  #65): the playfield's right half is its left half reflected, and costs
  writes only where a row changes.
- **Some asymmetry is cheap.** In the mirrored mode the playfield's
  middle register, PF1 (32 px on each side), can still differ left and
  right for two writes a line where it does. Rooms may use it where it
  helps a puzzle; the planner places those writes first, after the
  characters' colour changes.
- **The feeling of space off to the side** comes the way *Adventure*
  and Game 3 made it: rooms joined edge to edge, the same way every
  time, and the world kept as it was left. In Game 4 the sky helps: the
  clock and the clouds run on across rooms (#107), so stepping into the
  next room is stepping along under the same sky.
- **Tall rooms** stay: scrolling up and down costs nothing (#61).
- **Rooms reused turned (#103) narrows to flipped.** A tall room on its
  side is a wide room, and a mirrored room on its side is no longer
  mirrored, so rooms are not turned. Flipped top to bottom they stay
  mirrored and tall, as Games 1 to 3 flipped theirs. Sideways gravity is
  unaffected: down can still point at a wall.
- **Rooms of every shape** (the author, 2026-12-02): tall rooms that
  scroll up and down; screen-size rooms, a tall room one screen high;
  flipped rooms; sideways rooms, best one screen so the whole of them is
  in view; and split rooms. Mixed through the acts for variety.
- **A sideways room's ceiling mirrors its floor.** Down at the left wall
  makes the right wall the ceiling, and mirroring makes them the same
  shape, except PF1, which may differ. It suits split gravity: those
  falling left and those falling right stand on the same ground. Puzzles
  are built around it, as Game 3's were around its mirrored rooms.

## 109. Game 3: Headroom's Ceiling Is Solid Now

**Status:** FIXED (2026-12-02), in Game 3, while it is with playtesters.

**What was wrong.** Game 3's rules read each room's list of solid boxes
until a byte with its top bit set (`bmi`), meaning the end marker, 255.
Box numbers run on through a rules bank, and Headroom's ceiling, the
only solid in the game that is not a floor, is box 148 of bank 1. So the
list looked empty and the ceiling was never solid: a stack of any height
could rise through it, and the room's puzzle ("a ceiling over the way up
lets Flicker carry two short riders, never two tall ones", ROOMS.md)
could be skipped. The solver proved the room on the same ROM, so nothing
caught it.

**How it was found.** Porting Game 3's rules to C for Game 4 (prototype
3) and comparing the port with the ROM frame by frame. The port
copied the ROM, bug and all; reading the ROM's own tables showed the
list ending early.

**The fix.** The three loops that read the list stop at 255 itself
(`cmp #255` and `beq`, 2 bytes more each, in both rules banks: bank 1
has 125 bytes left, bank 4 397).

**Checked.**

- Game 3's 157 checks pass, every frame 262 lines, and the stored route
  still finishes every room, Headroom included: it never went through
  the ceiling.
- The dead-end search finds none in Headroom: everyone can get back
  from everywhere they can reach alone.
- Game 4's rules check, which plays the real ROM, now sees the ceiling
  block a stack (once in the quick run) and stop a stack's walk (6
  times), where before it saw neither; and it fails if that stops
  happening.

**Testers** with an earlier Game 3 build should take the new one.

## 110. Game 4, Prototype 3: In a Room That Falls Sideways, the Four Turn

**Status:** DECIDED (2026-12-03), by the author, on a mock. It replaces
one sentence of #103.

**The question.** #103's sideways gravity said: "Characters keep their
shapes (Stella stays tall); only which way is down changes." The rules,
ported to C in prototype 3, measure height along gravity. A character
that kept its shape against a wall would be 8 pixels thick along gravity
and 18 along the wall, so the rules would have to read width as height:
Stella would fit under every gap, and a stack along a wall would mean
something else. So either the four turn with their room, or the rules
learn a second kind of body. And does the sky turn with the room?

**What was looked at.** A mock drawn from prototype 1's own sprite
patterns and colours, not a ROM: one room with down, with down at the
left wall, with down at the right wall, and with down at the left wall
and the shapes kept upright (`games/04-stella-was-aware/tools/mock_gravity.py`).

![One room, four ways down](../games/04-stella-was-aware/art/gravity-mock.png)

**Decided.**

- **They turn.** In a room whose down points at a wall the four stand
  on the wall, feet to it and heads away, turned a quarter turn. Stella
  is 18 pixels long and 8 lines thick; Alex 6 wide and 16 tall; Marcus
  12 by 8; Flicker 8 by 6. Colour and the eyes at the head end are what
  tell them apart.
- **The sky stays at the top of the screen.** It is the world's sky, not
  the room's; the room turns under it.
- #103's sentence is replaced by these two.

**Why it holds together.** The rules never learn which way down points.
They run in a frame where x runs along the floor in pixels and y toward
the floor in du, and the units were picked so that they survive a turn:
a du is two pixels along gravity, and a pixel is one scanline along the
floor. So a character keeps its height and its width in every frame
(Stella is 9 du by 8 px however she falls), and a room that falls
another way is the same table. Only two things are new, both around the
rules (`src/arm/rules.h`, "gravity"):

- **Walls are the room's own** (`x_min`, `x_max` in `rules_room`): Game
  3's 4 and 156 for its rooms. A room with its floor on a wall has a
  floor as long as the screen is high and is 80 du high at most.
- **The frame on the screen**: `rules_rect_to_screen` and back, for the
  four ways down can point.

What turns over while it is played (#103's clock, and the world turned
over) has `rules_flip_room` and `rules_flip_world`: the picture stays,
the frame's y is mirrored, a speed toward the old floor becomes a speed
away from the new one, and what stood on the floor stands on the
ceiling if the room has one.

**Consequences to design with.**

- **Abilities stay with the bodies.** Measured along gravity Stella
  still jumps 21 du and Alex 10, and Alex (3 du) still fits the gaps
  Stella (9 du) bonks in. What the eye reads has swapped: on a wall
  Stella is the long low one and Alex the tall thin one.
- **A television makes more of it.** Its pixels are about two-thirds
  wider than a scanline is tall, so the turned are longer and thinner
  than the mock shows: Stella half again as long as she was tall, and
  40 per cent thinner. Walking along a wall is walking up and down the
  screen, a line a frame for her.
- **The stick stays as it has been in every game:** left and right walk
  along the floor, down and fire hands over. In a sideways room that is
  up and down the screen: trust the joystick, doubt your eyes. To be
  felt in a ROM before it is fixed.
- **A one-way ledge stays one-way in the new frame** after a turn, which
  is the other way round on the screen. A room on the clock wants solids
  where it will be turned.
- **Rooms are still not turned** (#108). A sideways room is a room of
  its own, one screen tall: a side wall for its floor, the other for its
  ceiling, each the shape of the other (#108).
- **The narration can lean into it.** In their own frame nothing has
  changed: they stand on a floor, heads away from it. Only the screen's
  view of them has, and Game 4 is where they notice such things. Seeds,
  not script: *The room was on its side. Down was a wall. Nobody fell
  far.* Stella: *Sideways, I look like Alex. He looks like me. Neither
  of us is saying it.* Alex: *A floor is a floor.*

**Checked** (`tools/check_rules.py`, 88 seconds).

- Game 3's ROM, frame by frame, as before, with the walls now read from
  each room: 220,238 frames of 577 cases.
- Gravity, against the same mapping written out again in Python:
  5,808 rectangles through the four frames and back; every room of the
  game (15) turned over within five spans and turned back to itself
  (an order among boxes of one top is not kept, and never mattered: a
  landing takes the first that overlaps, and all of one top land at the
  same height); 340 recorded ROM states at the moment of a turn; and a
  room built to be its own twin, played across a turn: the cast falls
  up and stands on the ceiling, a jump under way keeps its speed and
  the picture does not move, a tower arrives upside down, and a second
  turn puts everything back.
- Made to fail on purpose five ways, and failing each time: left drawn
  as right, a home mirrored without its height, a speed kept through the
  turn, a landing place kept through the turn, and the right wall a
  pixel too far (the ROM match catches that one).
- ARM (Thumb, -O2): 4,696 bytes of code, no library helpers.

**Open.**

- **Split gravity** (some fall against their room, #103) is a change
  inside the rules, not a frame: each character's fall axis, and a
  solver that learns it (#25). Next in the rules.
- Water, and the clock's flash and timing, wait for a room.
- Nothing has been seen move. A room drawn on the ARM and turned under
  the stick is the prototype that settles the stick.


## 111. Game 4, Prototype 3: A Room Whose Down Points at a Wall, Played

**Status:** BUILT (2026-12-06), to be tried in Stella and on the Harmony.
The first ROM where the rules (#110) and the drawing (#105) meet:
`games/04-stella-was-aware/src/proto3.asm`, `src/arm/proto3.c`, checked
by `tools/check_proto3.py` in `make`.

![The left wall, Stella jumping from her step, the right wall](../games/04-stella-was-aware/art/proto3-walls.png)

**What it is.** One mirrored room, a wall for a floor, two steps on it
and their twins on the ceiling (the other wall). The four play by Game
3's rules, unchanged: the rules run where down is down, and the frame is
turned onto the screen. SELECT puts the floor on the other wall. The
sky, the clouds and the day's clock are prototype 1's, without the stars
(the playfield is the room's).

**How the turned four are drawn.** Turned, every character is columns
two pixels wide (a du along gravity is two pixels), so a sprite at double
width draws one exactly. Stella is nine columns: her sprite draws eight
and its missile, 2 pixels, her crown, which is solid. Standing on a wall
the four line up one above another, and the two sprites are shared out
down the screen, moved between characters on a free line, as Game 3 did.
A third character on the same lines as two others waits a frame, the one
that has waited longest going first.

**The stick** (an assumption, to be felt): up and down walk along the
wall, fire jumps away from it, and toward the wall with fire takes the
next character (Game 3's down and fire, with down turned).

**The room's playfield** is mirrored and changes only where a step
begins or ends. A row's new PF1 and PF2 are written at the end of the
line before (the right half has drawn them by then), or, if that line
had no room, at the start of the line itself, before the left half
draws them. Room writes go before everything but the strobes.

**Checked** (random play on each wall, 195 frames sampled of 1,200):
every frame 262 lines; every character drawn exactly, turned, on both
walls; the room never missed a write; no move missed its line; the
ARM's busiest call 66,215 instructions; down walks down the wall on
both, fire leaves it, across with fire takes the next.

**Found on the way.** A step's write at the end of a line found no room
where a cloud's writes came late, and the step was never drawn: the room
now goes first, with the start of the next line as its second chance.

**Not yet.**

- **Three on the same lines** never happened in random play (only the
  held one moves), so waiting for a sprite is untested. A stack of three
  along a wall is the case to build.
- **Stella against the low bands.** Her orange is near the dusk-orange
  bands at the bottom of the sky; she is hard to see there. The sky keeps
  off the four's exact colours, not their near ones. To tune.
- **Seen in Stella, felt on a stick, run on the Harmony.**

**After the first play (2026-12-06).**

- **Taking the next character was hard.** It was "toward the wall with
  fire", and toward the wall swaps sides with the floor. Now the stick
  pushed across, either way, with fire takes the next: across is never
  a walk on a wall, so nobody has to work out which way the floor is.
  Game 3's down and fire stays for rooms with the floor at the bottom.
- **The clouds felt almost like parallax, so they are now.** The higher
  a cloud, the further off it is: smaller, thinner and slower. The top
  one drifts at a quarter of the low one's speed, so they pass each
  other. Fewer cloud lines are left off than before (453 and 125 against
  489 and 244), since the far clouds are shorter. Prototype 1 too.
