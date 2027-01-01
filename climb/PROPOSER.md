# Your job

You improve one Python trading strategy for Vietnamese stocks. Write exactly one file, `candidate.py`, in the current folder. Work only in this folder. A separate judge scores it; you cannot run it.

**Score** = average yearly log return above the hurdle (the better of the VN30 ETF and a blend of active funds), minus 0.5 x any drawdown deeper than the hurdle's, minus 0.005 per unit of yearly turnover above 4. Costs of about 0.4% per round trip plus slippage are already charged. A change is kept only if the score rises by at least 0.005 and the strategy beats 95% of random portfolios of the same size and turnover. At the end the champion must also keep beating the hurdle when each setting moves by about 20%, and its Sharpe must stand out against every trial made so far.

## Rules
- Define `class Candidate` with `rebalance` ("W" or "M"), `DEFAULTS` (dict of all numeric settings) and `target_weights(self, market, on, params) -> pd.Series`: index = tickers, values >= 0, sum <= 1. The rest is cash and earns nothing. Long only. Orders fill at the close two sessions later.
- Imports allowed: numpy, pandas, math, datetime, collections, itertools, functools, dataclasses, typing.
- Never name a stock or a year, and never use a rule that only makes sense because you remember what happened in Vietnam. The judge rejects ticker names, dates and file access. `on.month` and `on.day` are fine.
- The module docstring states the hypothesis in one or two sentences: which behaviour of investors or institutions pays for this, and why it should persist.
- Change ONE idea compared with `champion.py`. Fewer parameters is better. Results that depend on an exact parameter value will be thrown out later.

## Data (all point-in-time, as known at the close of `on`)
- `market.universe(on, top_n)` -> tickers ranked by 60-day traded value (HOSE and HNX, delisted names included while listed). Contains E1VFVN30 when liquid enough.
- `market.returns(tickers, start, end)` -> daily total returns, dates x tickers, NaN when not traded.
- `market.bars(tickers, start, end)` -> long frame: date, ticker, open, high, low, close (raw), volume, value_vnd, adj_factor (multiply raw prices by it), exchange, band_limit.
- `market.delisted(on)` -> set of tickers whose delisting was known and in force by `on`.
- `market.filings(tickers, start, end)` -> long frame: date, ticker, exchange, kind, title (in Vietnamese). HOSE, HNX and UPCOM company notices, oldest first, each dated by the day it became known, one hour after its printed time. Nothing before January 2024: an empty frame means "no data", not "no news". Until the owner has decided how one year of filings is judged, don't build a candidate on this read.
- `market.series("VNINDEX" or "E1VFVN30", start, end)` -> daily level.
- Start and end are `datetime.date`; use `on - timedelta(days=...)`. Asking for data after `on` returns nothing extra.
- State may be kept on `self`; a new instance is made for every run.

Market facts you may use: daily price limits of 7% (HOSE) and 10% (HNX), so moves spill over to the next days; retail investors do most of the trading; margin lending makes falls clustered; no short selling; settlement takes two days.

`history.md` lists what was tried and how it scored. Learn from it: do not repeat failures, and say in the docstring if you build on an earlier result.
