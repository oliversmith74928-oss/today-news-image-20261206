# Today's News in One Image: Sunday 6 December 2026

[![make.fun · u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/oliversmith74928-oss/today-news-image-20261206/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/oliversmith74928-oss/today-news-image-20261206/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

A single newspaper-style page summing up the world news of Sunday 6 December 2026 (UTC): one lead story plus six smaller stories, each naming its source and the date.

`main.py` (Python standard library only) draws a 1024×1024 PNG to `$MAKEFUN_OUTPUT_DIR/entry.png`. It runs with no network — every story is baked into the code, verified against reporting published on 5–6 December 2026.

## Stories

- **Lead — Bitcoin crashes below $48,000** (TradingView; Investopedia; Reuters): the rout deepens into the weekend after a US post-quantum encryption warning.
- **Kyiv** (Al Jazeera): Russian missiles and drones hit homes for a fourth night.
- **Fort Hood** (USA Today): Supreme Court clears the firing-squad execution.
- **Gambia** (Reuters): presidential vote; results due Sunday night.
- **Doha Forum** (Gulf Times): leaders seek to rebuild global trust.
- **India–Russia** (Reuters): Putin and Modi vow deeper trade.
- **Beirut** (Haaretz): Hezbollah chief vows defiance as protests roll on.

## Run

```sh
MAKEFUN_OUTPUT_DIR=output python3 main.py
```

Two runs produce byte-identical output (no clock, no randomness, no network).
