"""vnq.climb.forward: the 12-month paper run of the frozen champion against the VN30 ETF.

State lives in one folder: run.json (what was frozen, and when), weekly.jsonl
(append-only, one row per weekly step) and paper_trials.tsv (one row per replay).

Each step replays the run from its first day with the simulator that judged the
champion. A missed week therefore loses nothing, and the champion's memory of what it
holds survives between processes. Only index numbers are kept or printed, never holdings.
"""

import json
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from vnq import climb, trials
from vnq.climb import exposure
from vnq.costs import COSTS
from vnq.market import FILING_EXCHANGES, panel_market_factory
from vnq.store import Store

COST = "ssi"
MAX_LAG_DAYS = 14  # Tet closes the market for up to nine days
LAST_IN_SAMPLE = trials.OOS_START - timedelta(days=1)


class Refused(ValueError):
    """The paper run may not start or continue; nothing was recorded."""


def recorded_run(state_dir: Path) -> dict[str, Any] | None:
    """What was frozen at the start, or None when no paper run exists."""
    path = Path(state_dir) / "run.json"
    return json.loads(path.read_text("utf-8")) if path.is_file() else None


def weekly_rows(state_dir: Path) -> list[dict[str, Any]]:
    path = Path(state_dir) / "weekly.jsonl"
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text("utf-8").splitlines() if line.strip()]


def paper_months(state_dir: Path) -> int:
    """Calendar months with at least one recorded step of a real (not dry) run."""
    run = recorded_run(state_dir)
    if run is None or run["dry_run"]:
        return 0
    return len({row["as_of"][:7] for row in weekly_rows(state_dir)})


def _last_session(store: Store, on: date) -> date:
    """Newest day on or before `on` for which stocks, the VN-Index and the ETF all have a bar."""
    at_close = datetime.combine(on, time(15), tzinfo=climb.ICT)
    bars = store.as_of(at_close).read("bars_daily", start=on - timedelta(days=60), end=on)
    days = [set(pd.to_datetime(bars.loc[pick, "date"]).dt.date) for pick in (
        ~bars["ticker"].isin(["VNINDEX", "E1VFVN30"]), bars["ticker"] == "VNINDEX", bars["ticker"] == "E1VFVN30",
    )] if len(bars) else [set()]
    common = set.intersection(*days)
    last = max(common, default=None)
    if last is None or (on - last).days > MAX_LAG_DAYS:
        raise Refused(f"prices are stale: last complete session is {last}, wanted {on}. Refresh the store first")
    return last


def start(state_dir: Path, store: Store, on: date, *, dry_run: bool = False) -> dict[str, Any]:
    """Freeze the champion and its settings for 12 months from `on`."""
    path = Path(state_dir) / "run.json"
    today = datetime.now(climb.ICT).date()
    if path.is_file():
        raise Refused(f"a paper run already exists in {state_dir}")
    if dry_run and on > LAST_IN_SAMPLE:
        raise Refused(f"a dry run must start on or before {LAST_IN_SAMPLE}")
    if not dry_run and on < today:
        raise Refused(f"{on} is in the past: a paper run cannot be back-dated")
    champion = climb.load_pinned(climb.CHAMPION_PATH, climb.CHAMPION_SHA256)
    _last_session(store, on if dry_run else today)
    run = {
        "label": "unproven", "dry_run": dry_run, "champion": champion.name, "sha256": climb.CHAMPION_SHA256,
        "params": champion.DEFAULTS, "cost": COST, "start": on.isoformat(),
        "end": ((pd.Timestamp(on) + pd.DateOffset(years=1)).date() - timedelta(days=1)).isoformat(),
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(run, indent=1), encoding="utf-8")
    return run


def step(state_dir: Path, store: Store, on: date) -> dict[str, Any] | None:
    """Replay to the newest complete session and append one row; None if there is nothing new."""
    state_dir = Path(state_dir)
    run = recorded_run(state_dir)
    if run is None:
        raise Refused(f"no paper run in {state_dir}: use `vnq paper start` first")
    if run["dry_run"] and on > LAST_IN_SAMPLE:
        raise Refused(f"a dry run must stay on or before {LAST_IN_SAMPLE}")
    champion = climb.load_pinned(climb.CHAMPION_PATH, run["sha256"])
    begin, end = date.fromisoformat(run["start"]), date.fromisoformat(run["end"])
    rows = weekly_rows(state_dir)
    if on < begin:
        return None
    last = _last_session(store, min(on, end))
    if last < begin or (rows and last <= date.fromisoformat(rows[-1]["as_of"])):
        return None

    factory = panel_market_factory(store, last)
    config = trials.TrialConfig(champion.name, run["params"], begin, last, cost=run["cost"])
    with climb.registered(champion):
        result = trials.run(config, store, trials_path=state_dir / "paper_trials.tsv", market_factory=factory)
    nav = 100 * result.nav / result.nav.iloc[0]
    market = factory(store.as_of(datetime.combine(last, time(15), tzinfo=climb.ICT)))
    etf = market.series("E1VFVN30", begin, last)
    etf = 100 * (1 - COSTS[run["cost"]].buy_comm) * etf / etf.iloc[0]
    moved = [abs(float(nav[date.fromisoformat(r["as_of"])]) - r["strategy"]) for r in rows]
    row = {
        "as_of": last.isoformat(), "recorded_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "strategy": round(float(nav.iloc[-1]), 4), "etf": round(float(etf.iloc[-1]), 4),
        "drawdown": round(float((nav / nav.cummax() - 1).min()), 4), "restated": round(max(moved, default=0.0), 4),
        "exposure": exposure.split(nav, market, int(run["params"]["top_n"])),
    }
    with (state_dir / "weekly.jsonl").open("a", encoding="utf-8") as log:
        log.write(json.dumps(row) + "\n")
    return row


def health(state_dir: Path, worst_drawdown: float) -> list[str] | None:
    """Alerts for the recorded run, [] when healthy, None when there is no run to check."""
    run = recorded_run(state_dir)
    if run is None:
        return None
    rows, alerts = weekly_rows(state_dir), []
    worst = min((row["drawdown"] for row in rows), default=0.0)
    if worst < worst_drawdown:
        alerts.append(f"drawdown {worst:.2%} is worse than the limit {worst_drawdown:.2%}")
    last = rows[-1]["as_of"] if rows else run["start"]
    due = min(datetime.now(climb.ICT).date(), date.fromisoformat(run["end"]))
    if not run["dry_run"] and (due - date.fromisoformat(last)).days > MAX_LAG_DAYS:
        alerts.append(f"no step recorded since {last}: check the Monday job")
    return alerts


def filing_alert(store: Store) -> str | None:
    """Alert text when an exchange has no filings or its newest is over MAX_LAG_DAYS old."""
    now = datetime.now(climb.ICT)
    filings = store.as_of(now).read("filings")
    if filings.empty:
        return "no filings in store: check the weekly archive job"
    newest = pd.to_datetime(filings["known_at"], utc=True).groupby(filings["exchange"]).max()
    alerts = []
    for exchange in FILING_EXCHANGES:  # each on its own: one that still files would hide one that stopped
        if exchange not in newest:
            alerts.append(f"no {exchange} filings in store: check the weekly archive job")
        elif now - newest[exchange] > timedelta(days=MAX_LAG_DAYS):
            alerts.append(f"{exchange} filings are stale: newest is from {newest[exchange].tz_convert(climb.ICT):%Y-%m-%d} "
                          f"(over {MAX_LAG_DAYS} days old)")
    return "; ".join(alerts) or None
