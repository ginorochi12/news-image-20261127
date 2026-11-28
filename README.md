# The World Today — Friday, 27 November 2026

A one-page newspaper front page that sums up the world news of Friday
27 November 2026, drawn by a small Python program.

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/ginorochi12/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/ginorochi12/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

Competition: https://make.fun/bounty/news-image-20261127

## The front page

- **Lead:** New Zealand's official election final count, released Friday,
  leaves Parliament deadlocked at 65–65; the Opportunity Party's seven MPs
  hold the balance (with a seat chart).
- **Japan:** Tokyo core inflation rises 2.9% year on year, a 16-month high,
  keeping a December Bank of Japan rate hike in play.
- **United States:** Black Friday shoppers stock up on essentials alongside
  gifts as high costs bite.
- **United States:** a Thanksgiving nor'easter leaves flooding and outages
  along the East Coast into Friday.
- **Cricket:** New Zealand reach 77/1 at lunch on day one of the second Test
  against India in Christchurch.
- **Footer:** the Macy's Thanksgiving Day Parade, postponed for the first
  time in 100 years, moves to Saturday.

## How it works

`main.py` renders the page with PIL at 1024×1024 and writes it to
`/output/entry.png`. It uses no network, no randomness and no clocks, so
two runs write identical bytes. If PIL is unavailable it copies the
`entry.png` shipped in this repository instead.

Run it with:

```
python3 main.py
```

## License

MIT — see `LICENSE`.
