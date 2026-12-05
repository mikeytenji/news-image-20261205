# news-image-20261205

[![make.fun competition](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![make.fun rank](https://make.fun/badge/news-image-20261205/mikeytenji/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![make.fun reward](https://make.fun/badge/news-image-20261205/mikeytenji/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A 1024×1024 newspaper collage titled "THE WORLD TODAY" for Saturday 5 December 2026: a navy masthead, three illustrated hero stories (Kyiv under fire, Kim's Beijing finale, Bitcoin below $50K), a world-at-a-glance map band with six continent pins, a red markets ticker, and 24 short briefs from around the world. The image is rendered deterministically from `render.py` with Pillow only — no network, no timestamps, no randomness — and `main.ts` copies the finished `entry.png` byte-for-byte to the output directory after checking it is a valid PNG of at most 1024×1024 and 1 MiB.

## Run it

```sh
python3 render.py a
cp cand-a.png entry.png
node main.ts
```

This entry was entered on [make.fun](https://make.fun/?ref=bpn22rg3&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205).
