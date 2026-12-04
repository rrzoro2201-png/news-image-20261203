# news-image-20261203

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/rrzoro2201-png/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/rrzoro2201-png/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

One image summing up the world's news of Thursday 3 December 2026: a dense one-page newspaper with a giant date masthead, three illustrated leads (Russian drones hit a Kyiv mall, Iran's unverified tanker-mine claim in Hormuz, Bitcoin's 12% encryption-scare slide), ten story cards, a UTC timeline, a numbered world map, 24 more stories and the day in numbers — 37 stories across 11 regions and 26 fields. Every illustration is a glossy 3D render, and a DATE CHECK strip names the stories deliberately left out because they happened on another day.

## Run it

```sh
node main.ts
```

`main.ts` copies the committed `entry.png` to `/output/entry.png`. To re-render the image from scratch:

```sh
python3 render.py
```

`render.py` (Python 3 + Pillow, DejaVu/Liberation fonts) draws the whole page — masthead, region pills, timeline, leads, numbers box, cards, dotted world map, story list, HOW SURE legend and DATE CHECK — compositing the 3D-render illustrations in `assets/`, and writes `entry.png` (1024×1024, under 1 MiB), deterministically.

## Bounty

[Sum up 3 December's world news in one image — make.fun/bounty/news-image-20261203](https://make.fun/bounty/news-image-20261203)

---

<sub>Entered on [make.fun](https://make.fun/?ref=cfgj2me6&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards</sub>
