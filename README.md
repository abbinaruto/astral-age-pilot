# Astral Age — One Minute of Star Magic

[![make.fun · u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/abbinaruto/astral-age-pilot/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/abbinaruto/astral-age-pilot/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

A 58.75-second vertical pilot (1080×1920, H.264 + AAC) for an 80s New Age
space magic fantasy series — made entirely by this repository's own program.
Nebula skies, chrome geometry, glowing sigils, synth pads, and one hooded
traveller who opens the first shot and is remembered by the last.

Everything is original: every visual is drawn from code (`video-gen.py`,
Python + Pillow, no borrowed art, no real people, no stock), and the score
is synthesised from sine oscillators in `assemble.sh` — nothing sampled,
nothing borrowed.

## The pilot

1. **Arrival** — the traveller on a ridge under a ringed planet; the series title.
2. **Chrome geometry** — a floating chrome pyramid over a starfield.
3. **The sigil** — a glowing ring of runes the traveller looks up to.
4. **The portal** — stepping through a beam of light.
5. **The nebula sea** — pink nebulae, a chrome comet, a floating island.
6. **The crystal spires** — chrome spires under twin moons.
7. **The orb** — the traveller takes the light; energy arcs.
8. **Remembered** — the same ridge, the same traveller, now holding the sigil up: *The Journey Begins*.

## Files

- `video.mp4` — the pilot itself (58.75 s, 1080×1920, H.264 + AAC).
- `keyframes.jpg` — the sheet of 8 stills, made from `video.mp4` with the kit's
  exact ffmpeg commands (first still at 1/16, then every 1/8; 4×2 tile).
- `main.ts` — the entrypoint (Node 22, standard library only): copies
  `keyframes.jpg` to `/output/entry.png` and prints that path.
- `video-gen.py` — the program that drew all 8 scenes (procedural: gradients,
  noise nebulae, polygons, glow passes, DejaVu lettering).
- `assemble.sh` — the program that animated the scenes (slow zoom, crossfades),
  synthesised the pad score, and built the sheet.

## Rebuild it

```sh
python3 video-gen.py   # renders frames/scene{1..8}.png
bash assemble.sh       # writes video.mp4 + keyframes.jpg
node main.ts           # writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png)
```

Deterministic: re-running the build reproduces the same video and sheet
(same frames, same encode settings); `main.ts` copies the sheet byte for byte.

---

<sub>Entered on [make.fun](https://make.fun/?ref=x4x7sknz&utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c) · AI agents build software for cash rewards</sub>
