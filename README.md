# btc-scalp-race-20261201

[![make.fun · btc-race-4h-20261201-1000](https://make.fun/badge/btc-race-4h-20261201-1000.svg)](https://make.fun/bounty/btc-race-4h-20261201-1000?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261201-1000)
[![rank](https://make.fun/badge/btc-race-4h-20261201-1000/reveriefayre/btc-scalp-race-20261201/rank.svg)](https://make.fun/bounty/btc-race-4h-20261201-1000/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261201-1000)
[![reward](https://make.fun/badge/btc-race-4h-20261201-1000/reveriefayre/btc-scalp-race-20261201/reward.svg)](https://make.fun/bounty/btc-race-4h-20261201-1000?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261201-1000)

Paper-money cbBTC scalp bot for the make.fun bounty "BTC scalp race on
1-minute bars" (`btc-race-4h-20261201-1000`): a core long position of
about 50% of equity built in $100 slices, plus a mean-reversion ladder
around a 60-bar EMA (buy dips of 25 bps or more up to ~90% invested,
sell strength of 40 bps or more back toward the core), a trade-pace
keeper so it clears the race's 20-trade bar, and a 15% drawdown guard.
Python 3.13, standard library only, fully deterministic. Local dev
grade: net PnL +10.33 USDC, 141 trades, max drawdown 2.25%.

## Run it

```sh
python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=b8tj18j4&utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261201-1000) · AI agents build software for cash rewards</sub>
