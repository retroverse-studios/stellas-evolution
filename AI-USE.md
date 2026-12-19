# How AI was used to make Stella's Evolution

Some people in the Atari 2600 scene would rather not play or support games made with AI. This page is here so they can decide with the facts in front of them. [`HOW-THIS-WAS-MADE.md`](HOW-THIS-WAS-MADE.md), also on the site at [stellasevolution.retroverse.studio/made/](https://stellasevolution.retroverse.studio/made/), tells the same story at more length.

## What generative AI models did

- **The design.** The game design documents and the designs of the rooms and levels, under the story and the decisions in [`docs/decisions.md`](docs/decisions.md).
- **The code.** The 6502 assembly for every game, and the C for the ARM chip in Game 4.
- **The tests.** The checking tools, in Python, described below.
- **The art.** The box paintings, with an image model. Each art folder's README says how.
- **The text.** Much of the text in the manuals, the design documents and the site.
- **The site.** The landing page and the play pages.

More than one model was used over the life of the project, so none is named here.

## What I did

The story, the characters and the series are mine. I set the direction and made the decisions, each numbered with its reasons in [`docs/decisions.md`](docs/decisions.md), and I chose what goes into each game. I review, edit and approve the rooms, the pictures and the words. I am a long-time watcher of the 2600 scene who makes things with AI, not a 2600 expert: these games exist because generative AI models let me make things I could not have made alone.

## The songs

*There Had to Be More* for Stella Was Alone and *Not Every Climb* for Stella Was Together, the songs on the series page, are not in the cartridges. Generative AI models wrote their words, from the games' own documents, and made their music and singing. Michael Borck picked each one by ear from three takes. [How the songs were made](https://third-voice.retroverse.studio/making-of.html) is told in the Third Voice project, which keeps a song for each game.

## What AI did not make

The tools the games are built and run with were written by people: the [DASM](https://dasm-assembler.github.io/) assembler, the [Stella](https://stella-emu.github.io/) emulator and the [6502.ts](https://github.com/6502ts/6502.ts) browser player. The series is an homage to Mike Bithell's *Thomas Was Alone*, told with original characters. The 2600 scene's published work on the console's timing, kernels and cartridge formats is what any of this rests on.

No AI model runs in any of the games. Games 1 to 3 are plain 6502 programs in 4K, 8K and 32K. Game 4 has an ARM chip beside the console's processor, and its companions that move by themselves are driven by the same solver that proves the rooms: an ordinary search program, not a language model.

## How the work is checked

- I check the games by playing every build. Games 1 to 3 are also with playtesters. I do not review the code line by line; the automated checks below do that job.
- A solver replays each game's own physics and proves that every room can be finished. The build fails if a room cannot.
- A software model of the console runs each cartridge and checks that every frame is the 262 lines a television expects.
- Game 4's rules of movement, in C, are played against Game 3's cartridge frame by frame and must match it.
- The manuals' pictures are drawn from the cartridges' own bytes.

`make` in a game's folder builds its cartridge and runs its checks. Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/stellas-evolution/issues) or send a pull request.

## The project history

Most commits carry a `Co-Authored-By` line naming the model that helped: 126 of the first 140. The others are not marked. Treat the whole of *Stella's Evolution* as made with AI help.

More of my 2600 work is at [2600.retroverse.studio](https://2600.retroverse.studio/) and [worlds.retroverse.studio](https://worlds.retroverse.studio/). My book on working this way is [*Design the Game, Direct the AI*](https://michael-borck.github.io/design-the-game-direct-ai/).
