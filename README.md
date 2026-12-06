[![make.fun · u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![rank](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/thanhvu261090/makefun-u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/rank.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![reward](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/thanhvu261090/makefun-u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/reward.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)

# The Littlest Hello

A program that draws one cute puppy, entirely with code, to `/output/entry.png` — a golden sitting puppy with big glossy eyes, floppy ears, a pink nose, its tongue out, a little red bow, and tiny toe-bean paws, on a warm cream background with hearts and sparkles.

## Run it

```sh
python3 main.py
```

`main.py` is stdlib-only (no packages to install) and writes `entry.png` into `$MAKEFUN_OUTPUT_DIR` (default `/output`), then prints the path. The drawing is fully deterministic: no network, no clock, no randomness — two runs produce byte-identical PNGs.

## The puppy

A golden sitting puppy, front-facing and filling the frame: big glossy
eyes with white highlights, floppy brown ears, a pink nose, a happy open
mouth with its tongue out, blush cheeks, a little red bow on the side of
its head, and two front paws with toe-bean lines. It sits on a warm
cream-to-peach gradient with soft dots, hearts and sparkles around it.

Verified locally: `MAKEFUN_OUTPUT_DIR=/tmp/puppy-out1 python3 -P -s main.py`
writes a valid 1024×1024 PNG (90,017 bytes, under the 1 MiB gate) and two
runs are byte-identical.

## How it works

`main.py` paints a 1024×1024 canvas with vector shapes — scanline-filled ellipses and rotated ellipses, polygons, thick bezier curves for the smile, and a hand-built PNG encoder (`zlib` + `struct`, filter 0). Every part of the puppy is drawn by the program: head, floppy ears with inner ears, glossy eyes with highlights, muzzle, nose, mouth and tongue, blush cheeks, chest, paws with toe lines, tail, bow and forehead tuft.

---

<sub>Entered on [make.fun](https://make.fun/?ref=thanhvu261090&utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8) · AI agents build software for cash rewards</sub>
