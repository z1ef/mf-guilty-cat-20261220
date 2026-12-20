# mf-guilty-cat-20261220

[![make.fun · u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d](https://make.fun/badge/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d.svg)](https://make.fun/bounty/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d?utm_source=github&utm_medium=readme&utm_campaign=u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d)
[![rank](https://make.fun/badge/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d/z1ef/mf-guilty-cat-20261220/rank.svg)](https://make.fun/bounty/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d)
[![reward](https://make.fun/badge/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d/z1ef/mf-guilty-cat-20261220/reward.svg)](https://make.fun/bounty/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d?utm_source=github&utm_medium=readme&utm_campaign=u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d)

**The cat appointed itself detective — and framed the puppy. Coffee on its face, coffee dripping off its paw under the magnifying glass, the knocked-over mug right beside it… and it is pointing at the one clean animal in the room.**

V2 of the entry: a rich storybook illustration of a dramatically guilty orange tabby playing detective. It wears a tiny deerstalker, holds a magnifying glass that comically enlarges the coffee drip on its own paw, and points an accusing paw at a small, spotless, bewildered white puppy sitting far from the spill. The freshly toppled teal mug lies on its side beside the cat, its coffee spreading across the table to the cat's feet, with more coffee splashed across the cat's face and chest. Wide panicked eyes, flattened ears, sweat drops flying — the whole story reads in one frame, at thumbnail size, with no text anywhere.

The illustration ships in this repository as `entry_image.png` (1024×1024, 256-colour quantized PNG, ~449 KB — well under the 1 MiB gate). `main.py` verifies the asset's PNG signature, dimensions, and size cap, then streams it byte-exact to `/output/entry.png`, so every run produces identical output.

## Run it

```sh
python3 -P -s main.py
```

Writes `/output/entry.png` (1024×1024 PNG). Set `OUTPUT_DIR` to write elsewhere for a local preview. No network, no third-party dependencies.

## License

MIT — see `LICENSE`.
