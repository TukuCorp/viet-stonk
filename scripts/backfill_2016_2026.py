"""One-shot historical backfill 2016-01-01..2026-12-06 into the vnq store (data/).

Built from live probes on 2026-12-06 (see research/lanes/vnq-backfill-g0.md):
- fmarket monthly slices return a single row shifted far into the past, and a
  single wide window (2016..2026-12-06) truncates at 2025-10-31. A wide window
  with toDate=2027-06-30 reaches 2026-12-04, so this script unions several
  wide windows per fund (stopping early once coverage reaches 2026-12-01)
  and dedups on the store natural key (fund, nav_date).
- vietstock PageSize=3000 returns full history in 1 request/ticker, but the
  demo endpoint only serves a whitelist (of the 50 liquid names: BVH, SSI,
  VCB, VIC, VNM; the rest return null). vndirect finfo `q=code:<T>&size=3000`
  returns one ticker's full listed history per request (TCB: 2126 rows), so
  the remaining liquid names come from vndirect (DEC-005 fallback; vietstock
  still wins where both exist). No TAR on vndirect, so adj_factors exist
  only for the five vietstock tickers. E1VFVN30/VNINDEX: cafef monthly
  slices (PageSize cap 30); cafef_delisted monthly slices stitch delisted.

Parsed frames are grouped per source and ingested once per table (not once
per request), so data/tables holds a handful of parquet parts; raw payloads
are still archived immutably via Store.put_raw for every fetch. Fetches run
on a small thread pool; failures are isolated and reported, never fatal.
"""

import argparse
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import replace
from datetime import date, datetime, timezone
from pathlib import Path

import pandas as pd

from vnq import archive
from vnq.sources import get_source, live_fetch
from vnq.sources._helpers import month_slices
from vnq.sources._types import Request
from vnq.sources.fmarket import PRODUCTS
from vnq.store import Store

SINCE = date(2016, 1, 1)
END = date(2026, 12, 6)
UTC = timezone.utc

LIQUID_50 = (
    "VNM VIC VHM VCB BID CTG TCB MBB ACB VPB STB HDB TPB SHB HPG HSG NKG FPT MWG MSN "
    "SAB VJC GAS PLX POW GVR SSI VND VCI HCM KDH NLG NVL PDR DIG DXG KBC BCM REE PNJ "
    "DGC DPM DCM VHC ANV FRT DGW VRE BVH GEX"
).split()
EXCHANGE = {t: "HOSE" for t in LIQUID_50} | {"SHB": "HNX"}
DELISTED = {"ROS": "HOSE", "BCG": "HOSE", "TCD": "HOSE", "AMD": "HOSE"}
FMARKET_URL = "https://api.fmarket.vn/res/product/get-nav-history"
CAFEF_URL = "https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx"
VIETSTOCK_URL = "https://api-demo.vietstock.vn/demo/stocktradinghistory"
FMARKET_TO_DATES = ["2026-12-06", "2027-06-30", "2027-12-31", "2028-06-30", "2028-12-31"]
DEDUP_KEYS = {
    "bars_daily": ["ticker", "date", "source"],
    "adj_factors": ["ticker", "ex_date"],
    "fund_nav": ["fund", "nav_date"],
}


def fetch_frames(store, source, requests, now, workers=6):
    """Fetch+put_raw+parse many requests; return (frames_by_table, failures)."""
    frames: dict[str, list[pd.DataFrame]] = {}
    failures: list[str] = []

    def one(req):
        return replace(live_fetch(req), fetched_at=now)

    raws = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(one, req): req for req in requests}
        for fut in as_completed(futures):
            req = futures[fut]
            try:
                raws.append(fut.result())
            except Exception as exc:  # isolate per-request failures
                failures.append(f"{req.url} {dict(req.params or {})}: {type(exc).__name__}: {exc}")
    for raw in raws:
        store.put_raw(raw)
        for table, df in source.parse(raw).items():
            if df is not None and len(df):
                frames.setdefault(table, []).append(df)
    return frames, failures


def _pit_ok(df):
    """Keep only rows knowable at fetch time (store invariant I1: known_at <= fetched_at)."""
    if not {"known_at", "fetched_at"} <= set(df.columns):
        return df
    return df[pd.to_datetime(df["known_at"]) <= pd.to_datetime(df["fetched_at"])]


def ingest_grouped(store, frames, label):
    """Concat + natural-key dedup per table, one ingest per table. Returns rows."""
    total = 0
    for table, parts in frames.items():
        df = pd.concat(parts, ignore_index=True)
        keys = [k for k in DEDUP_KEYS.get(table, []) if k in df.columns]
        if keys:
            df = df.drop_duplicates(subset=keys, keep="first")
        df = _pit_ok(df)
        n = store.ingest(table, df)
        total += n
        print(f"  {label}/{table}: ingested {n} rows (post-dedup)")
    return total


def fmarket_wide(store, now):
    """Union of wide windows per fund until coverage reaches 2026-12-01."""
    source = get_source("fmarket")
    total = 0
    for fund, pid in PRODUCTS.items():
        parts: list[pd.DataFrame] = []
        max_seen = date.min
        for to in FMARKET_TO_DATES:
            req = Request(
                source="fmarket",
                url=FMARKET_URL,
                method="POST",
                body=json.dumps(
                    {"productId": pid, "fromDate": SINCE.isoformat(), "toDate": to}
                ).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                meta={"fund": fund, "productId": pid, "toDate": to},
            )
            raw = replace(live_fetch(req), fetched_at=now)
            store.put_raw(raw)
            df = source.parse(raw)["fund_nav"]
            if len(df):
                parts.append(df)
                max_seen = max(max_seen, max(df["nav_date"]))
            if max_seen >= date(2026, 12, 1):
                break
        if parts:
            df = pd.concat(parts, ignore_index=True).drop_duplicates(
                subset=["fund", "nav_date"], keep="first"
            )
            before = len(df)
            df = _pit_ok(df)  # final NAV (as-at Fri) is knowable Mon: after a Sunday fetch
            if len(df) < before:
                print(f"  fmarket-wide/{fund}: dropped {before - len(df)} not-yet-known row(s)")
            n = store.ingest("fund_nav", df)
            total += n
            print(f"  fmarket-wide/{fund}: ingested {n} rows, max nav_date {max_seen}")
    return total


def vietstock_requests(tickers):
    return [
        Request(
            source="vietstock",
            url=VIETSTOCK_URL,
            params={
                "code": t,
                "FromDate": SINCE.isoformat(),
                "ToDate": END.isoformat(),
                "Page": "1",
                "PageSize": "3000",
            },
            meta={"ticker": t, "exchange": EXCHANGE.get(t, "HOSE")},
        )
        for t in tickers
    ]


def vndirect_requests(tickers):
    return [
        Request(
            source="vndirect",
            url="https://api-finfo.vndirect.com.vn/v4/stock_prices",
            params={"sort": "date:asc", "size": "3000", "q": f"code:{t}"},
            meta={"ticker": t, "floor": EXCHANGE.get(t, "HOSE")},
        )
        for t in tickers
    ]


def cafef_requests(source_name, symbols, exchanges, now):
    reqs = []
    for slice_from, slice_to in month_slices(SINCE, now):
        for ticker in symbols:
            reqs.append(
                Request(
                    source=source_name,
                    url=CAFEF_URL,
                    params={
                        "Symbol": ticker,
                        "StartDate": slice_from.strftime("%m/%d/%Y"),
                        "EndDate": slice_to.strftime("%m/%d/%Y"),
                        "PageIndex": "1",
                        "PageSize": "30",
                    },
                    meta={
                        "ticker": ticker,
                        "exchange": exchanges[ticker],
                        "fromDate": slice_from.isoformat(),
                        "toDate": slice_to.isoformat(),
                    },
                )
            )
    return reqs


def nearest_le(series_dates, values, anchor):
    """(date, value) of the latest observation on/before anchor, else None."""
    best = None
    for d, v in zip(series_dates, values, strict=True):
        if d <= anchor and (best is None or d > best[0]):
            best = (d, float(v))
    return best


def spot_checks(store):
    """Print + return exact coverage numbers for the summary report."""
    view = store.as_of(datetime(2027, 1, 1, tzinfo=UTC))
    out: dict = {}

    def span(df, col):
        vals = sorted(pd.to_datetime(df[col]).dt.date.unique()) if len(df) else []
        return {"n": int(len(df)), "min": str(vals[0]) if vals else None,
                "max": str(vals[-1]) if vals else None}

    bars = view.read("bars_daily")
    out["bars_daily"] = span(bars, "date")
    out["bars_daily"]["distinct_tickers"] = int(bars["ticker"].nunique()) if len(bars) else 0
    per_ticker = {}
    for t in ["E1VFVN30", "VNINDEX", "ROS", "BCG", "TCD", "AMD"]:
        sub = bars[bars["ticker"] == t] if len(bars) else bars
        per_ticker[t] = span(sub, "date") if len(sub) else {"n": 0, "min": None, "max": None}
        if len(sub):
            per_ticker[t]["sources"] = sorted(sub["source"].unique().tolist())
    out["per_ticker"] = per_ticker

    adj = view.read("adj_factors")
    out["adj_factors"] = span(adj, "ex_date")
    out["adj_factors"]["distinct_tickers"] = int(adj["ticker"].nunique()) if len(adj) else 0

    nav = view.read("fund_nav")
    funds = {}
    anchors = [date(2019, 6, 28), date(2022, 6, 30), date(2026, 6, 30)]
    for fund in sorted(PRODUCTS):
        sub = nav[nav["fund"] == fund].sort_values("nav_date") if len(nav) else nav
        info = span(sub, "nav_date") if len(sub) else {"n": 0, "min": None, "max": None}
        info["anchors"] = {}
        if len(sub):
            dates = list(pd.to_datetime(sub["nav_date"]).dt.date)
            for a in anchors:
                hit = nearest_le(dates, sub["nav"].tolist(), a)
                info["anchors"][str(a)] = (
                    {"nav_date": str(hit[0]), "nav": hit[1]} if hit else None
                )
        funds[fund] = info
    out["fund_nav"] = funds

    news = view.read("news")
    out["news"] = span(news, "published_at") if len(news) and "published_at" in news else {
        "n": int(len(news)), "min": None, "max": None}
    out["delistings_n"] = int(len(view.read("delistings")))
    out["oos_end_common"] = None
    if len(bars):
        common = None
        for t in ("E1VFVN30", "VNINDEX"):
            dates = set(pd.to_datetime(bars[bars["ticker"] == t]["date"]).dt.date)
            common = dates if common is None else common & dates
        future = sorted(d for d in (common or set()) if d.year == 2026)
        out["oos_end_common"] = str(future[-1]) if future else None
    print("SPOTCHECK_JSON_BEGIN")
    print(json.dumps(out, indent=1, sort_keys=True))
    print("SPOTCHECK_JSON_END")
    return out


def main():
    parser = argparse.ArgumentParser(description="Backfill 2016-2026 into the vnq store")
    parser.add_argument("--root", required=True, help="store root (this builds the old hindsight store, so there is no default)")
    args = parser.parse_args()
    now = datetime.now(UTC)
    store = Store(Path(args.root))
    print(f"backfill start {now.isoformat()} root={args.root} window={SINCE}..{END}")

    t0 = time.time()
    p0 = [get_source(n) for n in ("fmarket", "vinacapital", "dragon", "vnexpress_rss")]
    report = archive.run(store, p0, now)  # CLI-equivalent: default 35-day since
    print(
        f"P0 archive ({time.time()-t0:.0f}s): rows={report.rows_per_source} "
        f"failures={sorted(report.failures)}"
    )

    t0 = time.time()
    print("fmarket wide union...")
    fmarket_wide(store, now)
    print(f"fmarket wide done in {time.time()-t0:.0f}s")

    t0 = time.time()
    frames, failures = fetch_frames(store, get_source("vietstock"), vietstock_requests(LIQUID_50), now)
    ingest_grouped(store, frames, "vietstock")
    print(f"vietstock done in {time.time()-t0:.0f}s, failures={len(failures)}")
    for f in failures:
        print(f"  FAIL {f[:200]}")

    t0 = time.time()
    frames, failures = fetch_frames(store, get_source("vndirect"), vndirect_requests(LIQUID_50), now)
    if "bars_daily" in frames:  # guard: never ingest unfiltered whole-market replies
        frames["bars_daily"] = [
            df[df["ticker"].isin(LIQUID_50)] for df in frames["bars_daily"]
        ]
        frames["bars_daily"] = [d for d in frames["bars_daily"] if len(d)]
    ingest_grouped(store, frames, "vndirect")
    print(f"vndirect done in {time.time()-t0:.0f}s, failures={len(failures)}")
    for f in failures:
        print(f"  FAIL {f[:200]}")

    t0 = time.time()
    exch = {"VNINDEX": "HOSE", "E1VFVN30": "HOSE"}
    reqs = cafef_requests("cafef", ["VNINDEX", "E1VFVN30"], exch, now)
    frames, failures = fetch_frames(store, get_source("cafef"), reqs, now)
    ingest_grouped(store, frames, "cafef")
    print(f"cafef benchmarks done in {time.time()-t0:.0f}s, failures={len(failures)}")
    for f in failures[:20]:
        print(f"  FAIL {f[:200]}")

    t0 = time.time()
    reqs = cafef_requests("cafef_delisted", list(DELISTED), DELISTED, now)
    frames, failures = fetch_frames(store, get_source("cafef_delisted"), reqs, now)
    ingest_grouped(store, frames, "cafef_delisted")
    print(f"cafef_delisted done in {time.time()-t0:.0f}s, failures={len(failures)}")
    for f in failures[:20]:
        print(f"  FAIL {f[:200]}")

    out = spot_checks(store)
    (Path(args.root) / "backfill_spotcheck.json").write_text(
        json.dumps(out, indent=1, sort_keys=True), encoding="utf-8"
    )
    print("backfill complete")


if __name__ == "__main__":
    main()
