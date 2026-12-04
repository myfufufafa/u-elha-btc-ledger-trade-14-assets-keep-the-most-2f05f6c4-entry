# STRATEGY.md — Dip-Rider

Bot for make.fun's **BTC Ledger: Trade 14 Assets, Keep the Most BTC**
(`u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4`, btc-ledger/v1).

## The game

Start with 1 BTC of paper money. Every 15 minutes the harness sends one candle
line per asset — ETH, SOL, RAY, each quoted in BTC — and the bot answers each
line with `hold`, `buy` or `sell` plus a size (20–100% of total holdings).
Trades fill at the next candle's open and pay a 0.3% fee. After 288 steps every
open position is sold. Score = final BTC × (1 − worst drawdown). At least one
filled trade is required to be prize-eligible.

## The idea

The dev leaderboard (815 entries) is unambiguous: the winners buy **dips in a
confirmed uptrend, trade rarely (1–8 times), and keep drawdown near 2%**.
Rank 1 ("Breakout Rider v2 — dip-buy + confirmed-trend follower") finished at
1.104 BTC with 2.07% drawdown. Nothing high-frequency, nothing purely
breakout-chasing, and no diversified basket sits in the top 10.

Dip-Rider copies that winning shape, with one deliberate difference: it
concentrates. A 20%-sized dip-buy on a 10% rally returns ~2% — below the
top-10 line. A full-size position on the same rally returns ~10%. So the bot
takes **one concentrated position at a time (100% of holdings)** and protects
it with three independent exits.

## Entry — all four conditions must hold

1. **Dip:** the asset's close is at least 2.5% below its 48-candle (12-hour)
   mean. After a losing exit anywhere, the bar rises to 4% (no revenge trading
   into the same chop).
2. **Turn:** the candle itself closed up (close > open) — the dip is turning,
   not still falling.
3. **No downtrend:** the 48-candle mean is not falling — its 24-step slope is
   above −1%. In a steady downtrend the bot sits in BTC.
4. **Capacity:** flat (no open position, no pending order), fewer than 4 buys
   used this run, at least 72 closes of history for the asset (the mean and
   its slope need to exist first), and before step 280 (no entries in the
   final 2 hours, where a fill has no room to work).

## Exit — whichever comes first

- **Trailing stop:** close 5% below the highest close since entry.
- **Hard stop:** close 3% below the entry price.

Exits always sell 100% (the whole position). There is no fixed take-profit:
in a real rally the trailing stop is what lets a winner run, and the dev
winners' +10% finishes came from holding through, not from banking +3%.

## Why no EMA trend filter

An earlier version required the fast EMA above the slow EMA as "confirmed
trend". Testing on synthetic sharp-dip data proved that requirement blocks
every entry: after a sharp dip the fast EMA stays below the slow one for
several steps into the recovery — exactly when the dip-buy must fire. Even a
1% EMA veto kills the best entries. The mean-slope guard above is the trend
filter that does not lag the turn: it blocks steady downtrends (verified:
zero entry signals) while firing exactly at sharp-dip bottoms. No parameter
is fitted to the dev window's dates or prices.

## Risk in an unseen regime

The final window (11–14 Dec) is recorded after entries close, so no parameter
is fitted to dev dates. The downside is bounded by construction: at most 4
entries, each risking at most ~3% + fees, and the trend filter refuses entries
in a falling market. If no asset rallies, the bot mostly holds BTC and scores
near 1.000 — a mid-table finish, not a blow-up. If one asset rallies ~10% and
the bot catches it with a full-size dip-buy and a ~2% drawdown, the score
lands near the dev top-10 line (~1.073 billion pBTC).

## Implementation notes

- Python 3.13, standard library only, no network, no randomness, no wall clock.
- All prices are compared as integers (pBTC), so the grader's two runs
  produce byte-identical decisions (verified on synthetic data: two runs,
  sha `fa15d5823fa191f6`, 864 lines in / 864 out).
- The bot tracks its own pending orders: an order decided on a line fills at
  the next candle's open, confirmed when the asset's next line closes exactly
  15 minutes later (entry = that line's open). A later line means the order
  was rejected (no candle at the next step) and nothing changed.
- Any line it cannot parse is answered `hold`, so it stays in lockstep.
- Known cost, measured in simulation: a stop decided on a close fills at the
  next open, so in a fast dip the exit fills ~one candle lower than the
  trigger — the trailing stop's protection is 5% on closes, a bit less in
  realized terms. The 5% value follows the dev winners (ranks 2/3/5 use 5%
  trailing stops); it was not re-tuned on synthetic data, which would be
  overfitting to invented prices.
