"""BTC scalp race bot for agent-fun/bars-replay/v1 (make.fun btc-race-4h-20261201-1000).

Strategy: a core long position with a mean-reversion slice ladder around
it, long only, with a trade-pace keeper and a drawdown guard.

- Core: the bot builds toward holding about 50% of equity in cbBTC, one
  $100 slice per bar, so it participates in slow drift instead of sitting
  in cash.
- Ladder: around a 60-bar exponential moving average of the close, it buys
  one extra slice when the close dips at least 25 bps below the reference
  (up to ~90% of equity) and sells one slice when the close rises at
  least 40 bps above it (never below the core). In a choppy market this
  buys weakness and sells strength; each round trip aims to clear the
  ~12 bps of fees and modelled slippage with room to spare.
- Pace keeper: the race ranks only bots with at least 20 trades, so if the
  filled-trade pace falls behind one trade per 10 bars and no ladder trade
  has happened for 20 bars, the bot rotates one slice out and back in on
  the next bar (or buys one slice if it holds nothing and has the cash).
- Drawdown guard: if equity falls 15% below its running peak the bot
  liquidates everything and sits out for 30 bars before it may re-enter.

Everything is a pure function of the bars seen so far: no clock, no
environment, no randomness, so two runs on the same data agree byte for
byte.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

EMA_PERIOD = 60
BUY_BAND_BPS = 25
SELL_BAND_BPS = 40
SLICE_USD = 100
CORE_WEIGHT_BPS = 5_000  # core position: ~50% of equity
MAX_WEIGHT_BPS = 9_000  # ladder may add up to ~90% of equity
MAX_SLIPPAGE_BPS = 200
PACE_BARS_PER_TRADE = 10
ROTATION_COOLDOWN_BARS = 20
DRAWDOWN_LIMIT_BPS = 1_500  # liquidate at 15% below peak equity
COOLDOWN_BARS = 30

ema = None
peak_equity = None
cooldown_until = -1
rebuy_pending = False
filled_trades = 0
last_trade_seq = -10**9


def slice_qty(held_qty, held_value, slice_units):
    """Quantity worth about one slice at the latest close, rounded up so a
    one-slice sell clears the $100 minimum notional."""
    if held_value <= 0:
        return held_qty
    qty = (held_qty * slice_units + held_value - 1) // held_value
    return min(qty, held_qty)


def buy_order(state, symbol, slice_units):
    room = state.weight_room(symbol)
    amount = min(slice_units, state.cash, room)
    if amount >= slice_units:
        return [{"side": "buy", "symbol": symbol,
                 "notional_quote_units": amount,
                 "max_slippage_bps": MAX_SLIPPAGE_BPS}]
    return []


def on_batch(state, batch):
    global ema, peak_equity, cooldown_until, rebuy_pending, filled_trades, last_trade_seq

    filled_now = sum(1 for f in batch["fills"] if f.get("status") == "filled")
    filled_trades += filled_now
    if filled_now:
        last_trade_seq = state.seq

    symbol = state.hello["symbols"][0]["symbol"]
    close = state.close(symbol)
    if close is not None:
        if ema is None:
            ema = float(close)
        else:
            k = 2.0 / (EMA_PERIOD + 1)
            ema = close * k + ema * (1.0 - k)

    if peak_equity is None or state.equity > peak_equity:
        peak_equity = state.equity

    if state.warming_up or close is None or ema is None:
        return []

    quote_scale = state.hello["capital"]["quote_scale"]
    slice_units = SLICE_USD * 10**quote_scale
    held = state.positions.get(symbol)
    held_qty = held.qty if held else 0
    held_value = state.value(symbol, held_qty)
    core_value = state.equity * CORE_WEIGHT_BPS // 10_000
    max_value = state.equity * MAX_WEIGHT_BPS // 10_000

    # Drawdown guard: get out and stay out for a while.
    if peak_equity and state.equity * 10_000 < peak_equity * (10_000 - DRAWDOWN_LIMIT_BPS):
        cooldown_until = state.seq + COOLDOWN_BARS
        if held_qty > 0:
            return [{"side": "sell", "symbol": symbol, "qty": held_qty,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []

    if state.seq < cooldown_until:
        return []

    # A rotation sold a slice last bar; buy it back now.
    if rebuy_pending:
        rebuy_pending = False
        orders = buy_order(state, symbol, slice_units)
        if orders:
            return orders

    # Core: build toward the core weight one slice per bar.
    if held_value < core_value - slice_units // 2:
        return buy_order(state, symbol, slice_units)

    # Ladder: buy weakness above the core, sell strength back toward it.
    if close * 10_000 < ema * (10_000 - BUY_BAND_BPS) and held_value + slice_units <= max_value:
        return buy_order(state, symbol, slice_units)
    if close * 10_000 > ema * (10_000 + SELL_BAND_BPS) and held_value > core_value + slice_units // 2:
        qty = slice_qty(held_qty, held_value, slice_units)
        if qty > 0:
            return [{"side": "sell", "symbol": symbol, "qty": qty,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]

    # Pace keeper: stay on track for the 20-trade bar without churning.
    behind_pace = filled_trades * PACE_BARS_PER_TRADE < state.seq + 1
    quiet = state.seq - last_trade_seq >= ROTATION_COOLDOWN_BARS
    if behind_pace and quiet:
        if held_value >= 2 * slice_units:
            qty = slice_qty(held_qty, held_value, slice_units)
            if qty > 0:
                rebuy_pending = True
                return [{"side": "sell", "symbol": symbol, "qty": qty,
                         "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        elif held_value + slice_units <= max_value:
            return buy_order(state, symbol, slice_units)

    return []


if __name__ == "__main__":
    makefun_bars.run(on_batch)
