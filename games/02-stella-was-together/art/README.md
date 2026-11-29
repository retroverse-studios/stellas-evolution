# Box art: Stella Was Together

- `box-front.png`: the composed box front (1500×2000), in the frame of
  Game 1's box.
- `boxart-a.png`: the painting. **Used on the box.**

Generated locally with limn → SwarmUI → SDXL (`juggernautXL_v9`),
896×1152, as Game 1's was (see `games/01-stella-was-alone/art/README.md`).
SDXL can't spell, so the typography is composited afterward:

    python3 site/compose_box.py games/02-stella-was-together/art/boxart-a.png games/02-stella-was-together/art/box-front.png 2 "STELLA" "WAS TOGETHER"

The painting was made with a generative AI model and chosen, cropped and
approved by the author.

Negative prompt, and the style every prompt ends with:

    --negative "text, letters, words, typography, logo, watermark, signature, human, person, figure, astronaut, faces, vehicle, car, furniture, room interior, arcade cabinet, photo"
    "..., retro 1980s Atari-style painted illustration, gouache airbrush painting, dramatic rim lighting, no text"

The painting (seed 41 (its negative prompt was the shorter one in Game 1's README, with "people")):

    "1982 vintage video game box art, dramatic airbrushed sci-fi illustration: three glowing geometric monoliths standing together on the summit of a colossal tower of stacked stone slabs, a tall luminous red rectangle, a wide flat emerald green slab and a deep blue cube, the tower rising through clouds into a violet and amber dusk sky, light beams joining the three shapes, epic low perspective"
