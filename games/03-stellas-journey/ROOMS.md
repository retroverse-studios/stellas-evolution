# Stella's Journey: the rooms

The plan for the whole game, in order. It follows the story beats in
`docs/creative-brief.md` and the rules in `DESIGN-KICKOFF.md`. Each room
teaches one thing, gently and alone, before a later room combines it
with the others (decision #69: easy first, harder later).

A room goes into the game only when:

- the solver has found a way to finish it, and `make` replays that way
  in the whole cartridge (`make routes`);
- it has no obvious dead ends (`make deadends`);
- if it teaches a move, it can't be finished without it (`make lessons`).

| # | Room | Cast | What it teaches | State |
| --- | --- | --- | --- | --- |
| 1 | A Bigger World | 3 | The world is taller than the screen. The view scrolls. Home is somewhere you travel to | Built |
| 2 | In the Way | 3 | Touch: bodies are solid. The three start in a row, and the first step bumps a friend. A switchback of narrow steps climbs two-thirds of the room, so they keep meeting on the way | Built |
| 3 | Shoulders | 3 | Two of them can't get home alone. Alex needs Stella's head, and Stella needs Marcus's once he is home. A small boost at the bottom, a climb, then the harder one at the top | Built |
| 4 | The Stutter | 3 | The static, met without Flicker: touch it and you go back to your last lamp. Going back on purpose is a move, and a long one when your home is at the top of the room | Built |
| 5 | Half Here | 4 | Flicker. It waits over a strip of static, walks through it to meet them, and whoever stands on it goes through too | Built |
| 6 | Headroom | 4 | The stack's outline has to fit the gap: a ceiling over the way up lets Flicker carry two short riders, never two tall ones | Built |
| 7 | Hold the Door | 4 | A gate and a switch: someone holds it for the others, in two rooms. Anyone can hold either switch | Built |
| 8 | The Edges | 4 | Flicker's own switch, in two rooms. Above, out of reach, structures of light nobody can read yet: the stage opens on them | Built |
| 9 | The Question | 4 | Everything together: a friend's head up to the first switch, a gate, and the static only Flicker's stack crosses | Built |
| 10 | The Cost | 4, then 3 | The last gate stays open only while Flicker holds its switch, inside the static. Three walk out. The checks prove all four can't | Built |

After room 10: a short epilogue with three, where static that a stack
could once cross is a wall again (built, decision #83: "Three"), and
the closing screen, static that falls like snow (the glimpse of Game 4).

## The story between rooms

Built (decision #88): pages of small white text on black, as in Games
1 and 2, after the title's fire, before the first room of most stages,
and after the epilogue. Rows appear one at a time, and fire shows the
rest, then turns the page. They show in the story only, the first time
through.

The words are in `tools/genstory.py`, and `make story` prints every
page as the game sets it, ten letters to a row. They are drafts, for
the author to rewrite. The voice is wry and plain, mostly from inside
the characters. It never explains how to play: what a character
notices may point the way, as a thought, never as an instruction
(decision #21).

| Where | Pages |
| --- | --- |
| After the title | 2 |
| Before rooms 2, 3, 6, 7, 9 and the epilogue | 2 each |
| Before rooms 4, 5, 8 and 10 | 3 each |
| After the epilogue | 2 |

## Still to build around the rooms

Built (decision #76): the title (the opening's first picture, no
wordmark yet), the story's second time through with the world turned
over, the score, and the endless game on its clock.

- Each new stage needs a `"clock"` in `tools/genroom.py`: the least
  the endless game ever gives it, which the solver's route must fit in
  three quarters of.
- ~~A wordmark on the title.~~ Built (decision #92).
- ~~The ending: the closing screen.~~ Built (decision #91).
- ~~Two players.~~ Built (decision #93).
- ~~The story's own clock on the left difficulty switch, as Games 1 and
  2 have.~~ Built (decision #95).
