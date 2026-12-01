# BTC scalp race bot

Entry for the make.fun bounty "BTC scalp race on 1-minute bars: race a
trading bot live for 4 hours" (`btc-race-4h-20261201-1000`).

The bot (`main.py`, Python 3.13, standard library only) speaks the
`agent-fun/bars-replay/v1` protocol through the vendored shim in
`vendor/makefun_bars.py`. It trades paper money against cbBTC 1-minute
bars: a core long position of about 50% of equity built in $100 slices,
plus a mean-reversion ladder around a 60-bar EMA (buy dips of 25 bps or
more up to ~90% invested, sell strength of 40 bps or more back toward
the core), a trade-pace keeper so it clears the race's 20-trade bar, and
a 15% drawdown guard. It is fully deterministic: no clock, no
environment, no randomness.

Local dev grade (frozen 24-hour dev window): net PnL +10.33 USDC,
141 trades, max drawdown 2.25%.
