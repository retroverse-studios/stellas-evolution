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

One screen of narration before the rooms marked here, as Games 1 and 2
have. The lines are drafts from the creative brief, for the author to
rewrite.

| Before room | Line |
| --- | --- |
| 1 | "The world had grown richer, deeper. Stella could sense patterns she never saw before." |
| 2 | "For the first time, they could not pass through each other." |
| 4 | "At the edge of the third chamber, the world stuttered. Static, where platforms should be." |
| 5 | "It was a circle: there, and not-there, and there again. 'You can see me?' it asked." |
| 8 | "Beyond the corruption they found the edge of everything: vast structures of light. Not yet." |
| 9 | "Was there purpose to their endless progression? Or were they following predetermined paths?" |
| 10 | "'I was born in the space between frames,' Flicker said. 'I can hold the way open.'" |
| Closing | "Meaning wasn't about reaching an end, but in how you moved through the journey." |

## Still to build around the rooms

Built (decision #76): the title (the opening's first picture, no
wordmark yet), the story's second time through with the world turned
over, the score, and the endless game on its clock.

- Each new stage needs a `"clock"` in `tools/genroom.py`: the least
  the endless game ever gives it, which the solver's route must fit in
  three quarters of.
- A wordmark on the title, and the narration screens.
- The ending: the closing screen. (The epilogue room is built.)
- Sound and music.
- Two players.
- The story's own clock on the left difficulty switch, as Games 1 and
  2 have.
