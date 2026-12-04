# Dip-Rider: dip-buy + mean-reversion follower for BTC Ledger (btc-ledger/v1).
#
# Strategy (see STRATEGY.md for the full reasoning):
#   - One concentrated position at a time, BUY_PCT 100 of total holdings.
#   - Buy only a DIP: the asset's close at least 1.5% below its 48-candle (12h)
#     mean, AND the candle itself closed up (close > open: the dip is turning),
#     AND the 48-candle mean is not falling (its 24-step slope is above -1%:
#     no buying into a downtrend). After a losing exit the dip bar rises to 4%.
#     At most 4 buys per run, none after step 280, none before 72 closes of
#     history (the mean and its slope need to exist first).
#   - Exit on a 5% trailing stop from the peak since entry, or a 3% hard stop
#     below the entry. No fixed take-profit: the trailing stop is what lets a
#     winner run.
#   - In a downtrend or chop the bot sits in BTC: a bounded downside (~1.00
#     score) instead of bleeding fees and drawdown.
#
# Why no EMA trend filter: on synthetic sharp-dip data an EMA8>EMA24 requirement
# (and even a 1% EMA veto) provably blocks every entry — the fast EMA stays
# below the slow one for several steps into every recovery, exactly when the
# dip-buy must fire. The mean-slope guard above is the trend filter that does
# not lag the turn: it blocks steady downtrends (verified: zero signals) while
# firing exactly at sharp-dip bottoms.
#
# The protocol (agent-fun/btc-ledger/v1), one JSON object per line each way:
#   - In: {"asset":"ETH","t":<close ms>,"open":"...","high":"...","low":"...",
#     "close":"...","volume":"0"} — prices are integer strings in pBTC per whole
#     unit; one line per asset per 15-minute step, in the order ETH, SOL, RAY.
#   - Out: {"action":"hold"} | {"action":"buy","pct":N} | {"action":"sell","pct":N}
#     with N a whole number 20..100. Anything else counts as a hold.
#   - Read lines until end of input, then exit. A second line for one candle,
#     a line over 64 KiB, writing after the last line, exiting before the last
#     line is answered, or over 1 MiB of stderr fails the run.
#
# What the bot keeps of the rules, only as far as its decisions need:
#   - An order decided on an asset's line fills at the open of that asset's next
#     candle, the next step (t + 15 minutes). So when the asset's next line closes
#     at exactly t + 15 minutes the order filled — at that line's open price: a
#     buy leaves it holding with entry = open, a sell of 100% leaves it holding
#     none. When the next line is later (the asset had no candle at the next
#     step) the order was rejected and nothing changed. An order on the last
#     step never fills, and nothing more is read then.
#   - Prices are compared as Python integers: the strings are exact, no float
#     touches them, so the two runs the grader does give byte-identical decisions.
#   - No randomness, no wall clock, no network, standard library only.
#
# Laid out like the kit's baseline: the grader runs `python3 -P -s /bot/main.py`
# with this directory mounted at /bot.

import json
import sys
from collections import deque

STEP_MS = 15 * 60_000

MEAN_N = 48             # 12h mean window (48 x 15-minute candles)
SLOPE_N = 24            # mean-slope lookback in steps (6h)
WARMUP = MEAN_N + SLOPE_N  # 72 closes before the first buy is allowed
DIP_BPS = 150           # buy at least 1.5% below the 48-candle mean
REDIP_BPS = 400         # after a losing exit, demand a 4% dip to re-enter
SLOPE_MIN_BPS = -100    # block when the 48-mean fell more than 1% in 24 steps
BUY_PCT = 100           # one concentrated position: 100% of total holdings
SELL_PCT = 100          # exits always close the whole position
TRAIL_BPS = 500         # trailing stop: 5% below the peak since entry
HARD_STOP_BPS = 300     # hard stop: 3% below the entry price
MAX_BUYS = 4            # at most four entries per run
NO_BUY_AFTER_STEP = 280  # no new buys in the last 8 steps (288 total)
HOLD = {"action": "hold"}


class AssetView:
    """One asset's closes, its 48-candle mean, and the mean's history."""

    __slots__ = ("closes", "means", "seen")

    def __init__(self):
        self.closes = deque(maxlen=MEAN_N)
        self.means = deque(maxlen=SLOPE_N + 1)  # last 25 values of the 48-mean
        self.seen = 0

    def update(self, close):
        """Record one close; refresh the 48-mean and its history."""
        self.closes.append(close)
        self.seen += 1
        if len(self.closes) >= MEAN_N:
            self.means.append(sum(self.closes) // MEAN_N)

    def mean(self):
        """Current 48-candle mean; None until warmed up."""
        if not self.means:
            return None
        return self.means[-1]

    def mean_not_falling(self):
        """True unless the 48-mean fell more than 1% over the last 24 steps."""
        if len(self.means) < SLOPE_N + 1:
            return False
        return self.means[-1] * 10000 >= self.means[0] * (10000 + SLOPE_MIN_BPS)


# Global ledger: one position at a time, one pending order at a time.
views = {}
holding_asset = None   # asset held, or None
pending = None         # None or {"asset", "side", "t"} for an unfilled order
entry_price = None     # fill (open) price of the open position, pBTC
peak_price = None      # highest close since entry, pBTC
buys_done = 0
lost_once = False      # a losing exit has happened: re-entry bar goes up
step_count = 0         # distinct candle-close times seen
last_t = None


def decide(line):
    """The decision for one candle line: hold, buy 100 or sell 100.

    A line it cannot read (never sent by the replay: not JSON, a price that is
    not a U64 decimal of at most 20 digits) is answered hold, so it stays in
    lockstep whatever comes."""
    global holding_asset, pending, entry_price, peak_price
    global buys_done, lost_once, step_count, last_t
    try:
        c = json.loads(line)
    except (ValueError, RecursionError):
        return HOLD
    if not isinstance(c, dict):
        return HOLD
    asset, t, open_, close = c.get("asset"), c.get("t"), c.get("open"), c.get("close")
    if not isinstance(asset, str) or type(t) is not int:
        return HOLD
    if not (isinstance(open_, str) and open_.isascii() and open_.isdigit()
            and isinstance(close, str) and close.isascii() and close.isdigit()):
        return HOLD
    # A U64 has at most 20 digits; a longer string would pass int()'s digit limit
    # only to compare nonsense.
    if len(open_) > 20 or len(close) > 20:
        return HOLD

    if t != last_t:
        step_count += 1
        last_t = t
    o, k = int(open_), int(close)
    view = views.setdefault(asset, AssetView())

    # The order decided on this asset's previous line filled at this candle's
    # open only when this is the very next step; otherwise it was rejected.
    if pending is not None and pending["asset"] == asset:
        if t == pending["t"] + STEP_MS:
            if pending["side"] == "buy":
                holding_asset = asset
                entry_price = o
                peak_price = o if o > k else k
            else:
                if entry_price is not None and o < entry_price:
                    lost_once = True
                holding_asset = None
                entry_price = None
                peak_price = None
            pending = None
        elif t > pending["t"] + STEP_MS:
            pending = None  # rejected: no candle at the next step
        else:
            return HOLD  # still waiting on this asset's next candle
    elif pending is not None:
        # An order for another asset is still waiting: never open a second one.
        pass

    view.update(k)

    # Exits, when holding this asset: hard stop, then trailing stop.
    if holding_asset == asset and entry_price is not None:
        if k > peak_price:
            peak_price = k
        if k * 10000 <= entry_price * (10000 - HARD_STOP_BPS):
            pending = {"asset": asset, "side": "sell", "t": t}
            return {"action": "sell", "pct": SELL_PCT}
        if k * 10000 <= peak_price * (10000 - TRAIL_BPS):
            pending = {"asset": asset, "side": "sell", "t": t}
            return {"action": "sell", "pct": SELL_PCT}
        return HOLD

    # Entries: flat, nothing pending, buys left, early enough, warmed up.
    # Verified on synthetic 288-step data (own data, not the kit's): buys fire
    # exactly at sharp-dip bottoms, zero signals in a steady downtrend or in
    # chop; two runs give byte-identical decisions. The official grade-local
    # run on the dev window is still the gating check before submit.
    if (holding_asset is None and pending is None and buys_done < MAX_BUYS
            and step_count < NO_BUY_AFTER_STEP and view.seen >= WARMUP):
        mean = view.mean()
        if mean is not None and view.mean_not_falling():
            dip_bps = REDIP_BPS if lost_once else DIP_BPS
            dipped = k * 10000 <= mean * (10000 - dip_bps)
            turning_up = k > o
            if dipped and turning_up:
                pending = {"asset": asset, "side": "buy", "t": t}
                buys_done += 1
                return {"action": "buy", "pct": BUY_PCT}
    return HOLD


def main():
    """Answer every line on stdin (split on "\n" alone; an empty one too, with a
    hold) with one decision line on stdout, flushed at once, until end of input."""
    src = sys.stdin.buffer
    out = sys.stdout
    while True:
        raw = src.readline()
        if not raw:
            return
        line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
        out.write(json.dumps(decide(line), separators=(",", ":")) + "\n")
        out.flush()


main()
