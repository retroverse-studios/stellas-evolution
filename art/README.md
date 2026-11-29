# Series art: Stella's Evolution

- `series-key.png`: the painting at the top of the landing page. A dark
  monolith on a grid floor of red and green, and one beam of light.

Made the same way as the box paintings (see
`games/01-stella-was-alone/art/README.md`), at 1344 by 768, seed 333,
with a generative AI model, and chosen and approved by the author. The
model leaves a scribble like a signature in the bottom corner; the
landing page's copy, `site/series-key.jpg`, has the bottom 7% trimmed off.

    limn -m juggernautXL_v9 -s 1344x768 --seed 333 \
      --negative "text, letters, numbers, words, typography, logo, watermark, signature, frame, border, human, person, figure, astronaut, faces, vehicle, photo, 3d render, anime" \
      -o series-key.png \
      "1981 vintage video game box art, epic airbrushed science fiction painting, wide vista: a tall glowing red rectangular monolith standing alone on a black geometric platform in an immense dark void, far behind it a wide green slab, a blue cube and a small violet sphere of light wait on distant floating platforms, a thin rainbow beam of light crossing the horizon like a television scanline, deep indigo starfield, immense scale, deep shadows, rich saturated gouache and airbrush, 1980s pulp science fiction illustration"
