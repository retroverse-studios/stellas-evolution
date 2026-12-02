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

**Status:** designing. The story is in [`docs/creative-brief.md`](../../docs/creative-brief.md).
