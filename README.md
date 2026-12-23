[![make.fun](https://make.fun/badge/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d)](https://make.fun/c/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d)

# Caught Red-Pawed: The Guilty Dog Christmas Picture

Entry for [Caught Red-Pawed: The Guilty Dog Christmas Picture Contest](https://make.fun/c/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d) on make.fun.

## What it does

`main.py` draws one funny picture, procedurally, with the Python standard
library only (a hand-rolled PNG encoder using `zlib` + `struct`, truecolour
RGB, no PIL, no network, no randomness — fully deterministic).

The scene: a golden dog in a crooked Santa hat sits beside a ruined
Christmas dinner — an overturned roast turkey platter, a tipped-over gravy
boat with its puddle, scattered roast potatoes, an empty plate with a bent
fork, and a crumb trail leading straight to the dog's lifted paw. The dog's
big round eyes glance sideways, eyebrows raised, a gravy smear on its cheek:
the whole "it wasn't me" face, under a Christmas tree with lights and a
star. A banner across the top reads: **IT WASN'T ME!**

## How to run it

```sh
python3 -P -s main.py
```

Writes the picture to `/output/entry.png` (1024x1024, ~35 KB, well under
the 1 MiB limit). If `/output` is not writable it falls back to
`output/entry.png` next to `main.py`.

## Files

- `main.py` — the whole entry: canvas primitives, the scene, the PNG encoder.
- `LICENSE` — MIT.
