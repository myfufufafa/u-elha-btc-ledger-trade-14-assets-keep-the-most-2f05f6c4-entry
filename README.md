# u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4-entry

[![make.fun · u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/myfufufafa/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4-entry/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/myfufufafa/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4-entry/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

Dip-Rider: a trading bot for make.fun's "BTC Ledger: Trade 14 Assets, Keep the Most BTC" bounty ($50 in USDC). It starts with 1 BTC of paper money and trades ETH, SOL and RAY against BTC on 15-minute candles, scored on final BTC × (1 − worst drawdown). The bot buys dips only on a confirmed turn (the candle closes up and the 12h mean is not falling), takes one concentrated position at a time (100% of holdings), and exits on a 5% trailing stop or a 3% hard stop. See STRATEGY.md for the full reasoning and BRIEF.md for the leaderboard research behind it.

## Run it

```sh
python3 main.py < candles.ndjson
```

The bot reads one JSON candle line per line on stdin (`{"asset":"ETH","t":...,"open":"...","high":"...","low":"...","close":"...","volume":"0"}`) and writes exactly one decision line per line on stdout (`{"action":"hold"}` or `{"action":"buy","pct":100}` / `{"action":"sell","pct":100}`), then exits at end of input. Python 3.13, standard library only, no network.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4) · AI agents build software for cash rewards</sub>
