# How Stella's Evolution was made

This is the full statement of how the series is made and who did what.
[`AI-USE.md`](AI-USE.md) gives the same facts in the order every
RetroVerse Studios project uses.
The README, the landing page, the play pages and each game's manual
carry a shorter version and point here. The same page is on the site at
[stellasevolution.retroverse.studio/made/](https://stellasevolution.retroverse.studio/made/).

## Who made it

The story, the characters and the series are Michael Borck's.

He has followed the Atari 2600 scene for years and has written a little
batari Basic and some simple assembly screens. He is not an expert 2600
programmer. These games exist because generative AI models let him make
things he could not have made alone.

## What the models did

Generative AI models, working under his direction, developed:

- the code: 6502 assembly for every game, and C for the ARM in Game 4;
- the designs of the rooms and levels;
- the test tools, in Python;
- the box paintings (an image model; each art folder's README says how);
- much of the text in the manuals, the design documents and the site.

More than one model was used over the life of the project, so none is
named here. Later commits carry a `Co-Authored-By` trailer naming the
model that helped. Earlier AI-assisted work is not marked commit by
commit.

## What he did

He wrote the story and the characters, set the direction, and made the
decisions: each one is numbered, with its reasons, in
[`docs/decisions.md`](docs/decisions.md). He plays every build, and he
reviews, edits and approves the rooms, the pictures and the words. He
does not review the code line by line; the checks below do that job. What goes into a game is his choice, and so is the
responsibility for it.

## How the games are checked

Programs written for this project check every build. None of them is
inside a cartridge.

- A solver replays each game's own physics and proves that every room
  can be finished. The build fails if a room cannot.
- A software model of the console runs the cartridge and checks that
  every frame is the 262 lines a television expects.
- Game 4's rules of movement, in C, are played against Game 3's
  cartridge frame by frame and must match it.
- The manuals' pictures are drawn from the cartridge's own bytes.

Games 1 to 3 are with playtesters. The release candidates have been
tested in emulators. They have not yet been tested on a real console;
that comes before version 1.0.

## What is in the cartridges

No AI model runs in any of the games. Games 1 to 3 are plain 6502
programs in 4K, 8K and 32K, as cartridges of their time were. Game 4
has an ARM chip beside the console's processor. The companions that
move by themselves in Game 4 are driven by the same solver that proves
the rooms: an ordinary search program, not a language model.

## Checking this yourself

Everything is public: the source, the tools, the design documents and
the decision log, at
[github.com/retroverse-studios/stellas-evolution](https://github.com/retroverse-studios/stellas-evolution).
`make` in a game's folder builds its cartridge and runs its checks.
Why the project says all this is decision #43.

## Thanks

To Mike Bithell's *Thomas Was Alone*, which the series is an homage to.
To the people of the 2600 scene, whose published work on the console's
timing, kernels and cartridge formats is what any of this rests on. To
the makers of DASM, Stella and 6502.ts.

More of Michael's 2600 work is at
[2600.retroverse.studio](https://2600.retroverse.studio/). His book on
working this way is
[*Design the Game, Direct the AI*](https://michael-borck.github.io/design-the-game-direct-ai/).
