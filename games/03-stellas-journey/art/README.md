# Box art: Stella's Journey

- `box-front.png`: the composed box front (1500×2000), in the frame of
  Game 1's box.
- `boxart-a.png`: the painting. **Used on the box.**

Generated locally with limn → SwarmUI → SDXL (`juggernautXL_v9`),
896×1152, as Game 1's was (see `games/01-stella-was-alone/art/README.md`).
SDXL can't spell, so the typography is composited afterward:

    python3 site/compose_box.py games/03-stellas-journey/art/boxart-a.png games/03-stellas-journey/art/box-front.png 3 "STELLA'S" "JOURNEY"

The painting was made with a generative AI model and chosen, cropped and
approved by the author.

Negative prompt, and the style every prompt ends with:

    --negative "text, letters, words, typography, logo, watermark, signature, human, person, figure, astronaut, faces, vehicle, car, furniture, room interior, arcade cabinet, photo"
    "..., retro 1980s Atari-style painted illustration, gouache airbrush painting, dramatic rim lighting, no text"

The painting (seed 12):

    "1982 vintage video game box art, dramatic airbrushed sci-fi illustration: a small radiant violet orb of light floating at the centre of a towering wall of crackling golden static and lightning, a tall red rectangular monolith, a wide green slab and a blue cube sheltering behind the orb, impossibly tall black cliffs of ledges rising out of sight, dark indigo sky"
