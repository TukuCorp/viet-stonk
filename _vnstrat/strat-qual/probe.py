"""Probe <=2024-12-31 data shape. Writes probe.txt; prints 3-line summary."""

from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from vnq.store import Store

ICT = timezone(timedelta(hours=7), "ICT")
OUT = Path(__file__).with_name("probe.txt")

store = Store(Path("data"))
view = store.as_of(datetime(2024, 12, 31, 15, 0, tzinfo=ICT))
bars = view.read("bars_daily", start=date(2015, 1, 1), end=date(2024, 12, 31))
adj = view.read("adj_factors")
delist = view.read("delistings")

lines = []
lines.append(f"bars_rows={len(bars)} cols={list(bars.columns) if len(bars) else []}")
if len(bars):
    lines.append(f"date_min={bars['date'].min()} date_max={bars['date'].max()}")
    tickers = sorted(bars["ticker"].astype(str).str.upper().unique())
    lines.append(f"n_tickers={len(tickers)} tickers={','.join(tickers)}")
    lines.append(f"exchanges={sorted(bars['exchange'].astype(str).unique()) if 'exchange' in bars else 'NONE'}")
    lines.append(f"sources={sorted(bars['source'].astype(str).unique()) if 'source' in bars else 'NONE'}")
    lines.append(f"known_at_min={bars['known_at'].min()} known_at_max={bars['known_at'].max()}")
    lines.append(f"vnindex_rows={int((bars['ticker'].astype(str).str.upper()=='VNINDEX').sum())}")
    lines.append(f"e1_rows={int((bars['ticker'].astype(str).str.upper()=='E1VFVN30').sum())}")
    for t in ("VNINDEX", "E1VFVN30"):
        sub = bars[bars["ticker"].astype(str).str.upper() == t]
        if len(sub):
            lines.append(f"{t}: {sub['date'].min()}..{sub['date'].max()} n={len(sub)}")
lines.append(f"adj_rows={len(adj)} cols={list(adj.columns) if len(adj) else []}")
if len(adj):
    lines.append(f"adj_tickers={sorted(adj['ticker'].astype(str).str.upper().unique())}")
    lines.append(f"adj_ex_min={adj['ex_date'].min()} adj_ex_max={adj['ex_date'].max()}")
lines.append(f"delist_rows={len(delist)}")
if len(delist):
    lines.append(delist.to_string())
OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines[:6]))
