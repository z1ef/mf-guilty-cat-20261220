# mf-guilty-cat-20261220

[![make.fun · u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d](https://make.fun/badge/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d.svg)](https://make.fun/bounty/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d?utm_source=github&utm_medium=readme&utm_campaign=u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d)
[![rank](https://make.fun/badge/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d/z1ef/mf-guilty-cat-20261220/rank.svg)](https://make.fun/bounty/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d)
[![reward](https://make.fun/badge/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d/z1ef/mf-guilty-cat-20261220/reward.svg)](https://make.fun/bounty/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d?utm_source=github&utm_medium=readme&utm_campaign=u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d)

**Caught red-handed: one paw still in the air, coffee on the pads, paw-prints leading straight home — and the whole defence is "WASN'T ME!"**

A single-frame cartoon gag drawn by a pure-Python program (no third-party dependencies): a dramatically guilty orange cat frozen beside a freshly toppled teal mug. The evidence is all in the frame — the spill still spreading, a trail of coffee paw-prints from the pool to the cat's feet, the raised paw itself stained and dripping, tail tip dipped in the coffee, ears flattened, eyes darted hard away from the mug, sweat beads flying. The speech bubble carries the pretended innocence.

## Run it

```sh
python3 -P -s main.py
```

Writes `/output/entry.png` (1024×1024 PNG, well under 1 MiB). Set `OUTPUT_DIR` to write elsewhere for a local preview. The drawing is rendered at 2× supersampling with a hand-written rasterizer and PNG encoder, so output is byte-identical on every run.

## License

MIT — see `LICENSE`.
