# The World in One Day — Sunday 29 November 2026

[![Competition](https://make.fun/api/competitions/news-image-20261129/badge)](https://make.fun/bounty/news-image-20261129)
[![Rank](https://make.fun/api/competitions/news-image-20261129/rank-badge)](https://make.fun/bounty/news-image-20261129)
[![Reward](https://make.fun/api/competitions/news-image-20261129/reward-badge)](https://make.fun/bounty/news-image-20261129)

One image that sums up the world's news of Sunday 29 November 2026:
40 stories across 7 regions — Spain's snap election, Taiwan's local
elections and nuclear referendum, the Hormuz tanker-mine claim, the
Ukraine drone war, the Kunar school blast, the Myanmar wedding strike,
Macy's 100th parade, the Los Angeles quake, and more — as a broadsheet
front page with a numbers strip, a UTC timeline, a world map with
numbered pins, and a DATE CHECK box naming the older stories left out.

## How it is made

`build_image.py` (Python 3, Pillow) composes `entry.png` (1024×1024)
from 14 AI-generated photorealistic illustrations in `art/` — 3 lead
photos, 10 smaller photos, and a plain world map — plus typeset text.
The photos are illustrations of real events, not press photographs;
the footer of the image says so.

## How to run

```sh
python3 build_image.py   # rebuilds entry.png (deterministic)
python3 main.py          # copies entry.png to /output/entry.png
```

`main.py` is stdlib-only, writes the same bytes on every run, and needs
no network. The image is a whole PNG of at most 1 MiB and 1024×1024.

## License

MIT. Built for the make.fun bounty
[news-image-20261129](https://make.fun/bounty/news-image-20261129)
— $100 shared by the top 50 entries.

Made with [make.fun](https://make.fun/r/6nsvfpxe).
