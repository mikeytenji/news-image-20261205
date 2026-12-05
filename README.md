# THE WORLD TODAY — Saturday 5 December 2026

A 1024×1024 newspaper collage summarising world news for Saturday 5 December 2026: a hero row of three illustrated panels (Kyiv under fire, Kim's Beijing finale, Bitcoin below $50K), a world map band, a markets ticker, and 24 briefs across 6 regions (Europe, Mideast, Asia, Americas, World).

make.fun anchor (from kit init): `makefun anchor 06cbd6ca2f428ff866ca34c67e6161c3254a99dc round 34542131`

Bounty: https://make.fun/bounty/news-image-20261205

## Reproduce

```sh
python3 render.py a   # renders cand-a.png (entry.png is committed from this)
node main.ts          # copies entry.png byte-for-byte to the output dir
```

`main.ts` is a stdlib-only copy-gate: it reads the committed `entry.png` beside it and writes it byte-for-byte to `$MAKEFUN_OUTPUT_DIR` (absolute) or `output/` under the bot dir. No network, no randomness, no timestamps.
