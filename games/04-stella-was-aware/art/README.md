# Box art: Stella Was Aware

- `box-front.png`: the composed box front (1500×2000), in the frame of
  Game 1's box.
- `boxart-a.png`: the painting. **Used on the box.**

Generated locally with limn → SwarmUI → SDXL (`juggernautXL_v9`),
896×1152, as Game 1's was (see `games/01-stella-was-alone/art/README.md`).
SDXL can't spell, so the typography is composited afterward:

    python3 site/compose_box.py games/04-stella-was-aware/art/boxart-a.png games/04-stella-was-aware/art/box-front.png 4 "STELLA" "WAS AWARE" 0.38

The painting was made with a generative AI model and chosen, cropped and
approved by the author.

Negative prompt, and the style every prompt ends with:

    --negative "text, letters, words, typography, logo, watermark, signature, human, person, figure, astronaut, faces, vehicle, car, furniture, room interior, arcade cabinet, photo"
    "..., retro 1980s Atari-style painted illustration, gouache airbrush painting, dramatic rim lighting, no text"

The painting (seed 23):

    "1982 vintage video game box art, dramatic airbrushed sci-fi illustration: four tiny luminous geometric shapes, red, green, blue and violet, at the edge of a dark world, gazing at an immense rainbow aurora of light structures and beams filling the heavens, prismatic rays, stars, transcendent and hopeful, wide epic vista"

# Other pictures

- `proto1-day.png`, `proto1-skies.png`: frames of prototype 1, from its
  checks.
- `gravity-mock.png`: made by `tools/mock_gravity.py`, the mock decision
  #110 was made on. Not a ROM: prototype 1's own sprites, drawn.

