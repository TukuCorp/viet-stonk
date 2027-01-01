"""vnq.climb.forward: the 12-month paper run of the frozen champion against the VN30 ETF.

State lives in one folder: run.json (what was frozen, and when), weekly.jsonl
(append-only, one row per weekly step), accepted.jsonl (holes in prices the owner let
pass, by day) and paper_trials.tsv (one row per replay).

Each step replays the run from its first day with the simulator that judged the
champion. A missed week therefore loses nothing, and the champion's memory of what it
holds survives between processes. Only index numbers are kept or printed, never holdings.
"""

import json
import subprocess
from dataclasses import asdict
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from vnq import climb, trials
from vnq.climb import exposure
from vnq.costs import COSTS
from vnq.market import FILING_EXCHANGES, panel_market_factory
from vnq.store import Store, write_whole

REPO = Path(__file__).resolve().parents[3]
COST = "ssi"
MAX_LAG_DAYS = 14  # Tet closes the market for up to nine days
# A session with fewer stocks than this share of the usual number was only half fetched. From 2016 to 2024
# no session fell below 98%, except two days in 2018 when HOSE was shut. One failed batch leaves about 96.7%.
WHOLE = 0.97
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


def accepted_holes(state_dir: Path) -> list[dict[str, Any]]:
    path = Path(state_dir) / "accepted.jsonl"
    return [json.loads(line) for line in path.read_text("utf-8").splitlines()] if path.is_file() else []


def _bars(store: Store, on: date, since: date) -> pd.DataFrame:
    """Prices known at the close of `on`, from 60 days before `since`."""
    at_close = datetime.combine(on, time(15), tzinfo=climb.ICT)
    bars = store.as_of(at_close).read("bars_daily", start=min(since, on) - timedelta(days=60), end=on)
    if bars.empty:
        raise Refused(f"prices are stale: the store has none in the 60 days to {on}. Refresh the store first")
    return bars.assign(date=pd.to_datetime(bars["date"]).dt.date)


def _holes(bars: pd.DataFrame, since: date, last: date) -> dict[date, str]:
    """What is missing in each incomplete session from `since` to `last`, the session that closes the week."""
    marks = {name: set(bars.loc[bars["ticker"] == name, "date"]) for name in ("VNINDEX", "E1VFVN30")}
    shares = bars[~bars["ticker"].isin(list(marks))]
    stocks, hose = shares.groupby("date")["ticker"].nunique(), set(shares.loc[shares["exchange"] == "HOSE", "date"])
    holes = {}
    for day in sorted(d for d in set(bars["date"]) if since <= d <= last):
        if day != last and day not in hose and not any(day in days for days in marks.values()):
            continue  # HOSE was shut that day, as on 23 January 2018; no refresh can fill it
        found, usual = int(stocks.get(day, 0)), float(stocks[stocks.index < day].tail(20).median())
        # The source itself has no VNINDEX for 17 May 2024: an old hole like that must not block the run for good.
        missing = [name for name, days in marks.items() if day not in days and (day == last or name == "E1VFVN30")]
        if found == 0 or found < WHOLE * usual:
            missing.append(f"only {found} stocks, usually {usual:.0f}")
        if missing:
            holes[day] = ", ".join(missing)
    return holes


def _last_session(store: Store, on: date, since: date | None = None, accepted: frozenset[date] = frozenset()) -> date:
    """Newest session on or before `on`; Refused when it is old, or when prices are missing in it or in a session from `since`.

    A hole on an `accepted` day is let through, but such a day is never the newest session: a row needs whole prices.
    """
    bars = _bars(store, on, since or on)
    sessions = sorted(set(bars["date"]))
    while sessions and sessions[-1] in accepted and _holes(bars, sessions[-1], sessions[-1]):
        sessions.pop()
    if not sessions or (on - sessions[-1]).days > MAX_LAG_DAYS:
        raise Refused(f"prices are stale: last session is {max(sessions, default=None)}, wanted {on}. Refresh the store first")
    last = sessions[-1]
    for day, missing in _holes(bars, min(since or last, last), last).items():
        if day not in accepted:
            raise Refused(f"prices for {day} are incomplete ({missing}). Refresh the store first")
    return last


def accept(state_dir: Path, store: Store, day: date, reason: str) -> dict[str, Any]:
    """Let the run pass the hole in prices on `day`, which no refresh could fill. Only the owner calls this."""
    run, rows = recorded_run(state_dir), weekly_rows(state_dir)
    if run is None:
        raise Refused(f"no paper run in {state_dir}: use `vnq paper start` first")
    first = date.fromisoformat(rows[-1]["as_of"]) + timedelta(days=1) if rows else date.fromisoformat(run["start"])
    until = min(datetime.now(climb.ICT).date(), date.fromisoformat(run["end"]), *([LAST_IN_SAMPLE] if run["dry_run"] else []))
    if not first <= day <= until:
        raise Refused(f"only a day after the last recorded week can be accepted: {first} to {until}")
    if not reason.strip():
        raise Refused("give a reason: it goes into the weekly record")
    already = accepted_holes(state_dir)
    if day.isoformat() in {hole["day"] for hole in already}:
        raise Refused(f"{day} is already accepted")
    bars = _bars(store, until, day)
    missing = _holes(bars[bars["date"] <= day], day, day).get(day)
    if missing is None:
        raise Refused(f"nothing to accept on {day}: its prices are complete, or the market was shut")
    hole = {"day": day.isoformat(), "missing": missing, "reason": reason.strip(),
            "accepted_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    lines = "".join(json.dumps(h) + "\n" for h in [*already, hole])
    write_whole(Path(state_dir) / "accepted.jsonl", lambda part: part.write_text(lines, encoding="utf-8"))
    return hole


def _git(*args: str) -> str | None:
    """Output of a git command in this repo; None when git or the repo cannot answer."""
    try:
        done = subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, encoding="utf-8", timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done.stdout.strip() if done.returncode == 0 else None


def _changes(run: dict[str, Any]) -> list[str]:
    """Cost rates and code that differ from what the run was started with; runs from before these were kept say nothing."""
    changes = []
    if run.get("rates"):
        then, now = run["rates"], asdict(COSTS[run["cost"]])
        changes += [f"cost rate {k}: {then.get(k, 'none')} at the start, {now.get(k, 'none')} now"
                    for k in sorted(then | now) if then.get(k) != now.get(k)]
    if run.get("unsaved"):
        changes.append(f"code at the start had edits that no commit holds: {', '.join(run['unsaved'])}")
    if run.get("commit"):
        # Files, not commit names: a commit that only publishes a page changes nothing here. Unsaved edits count.
        files = _git("diff", "--name-only", run["commit"], "--", "src/vnq")
        if files is None:
            changes.append(f"code: cannot be compared with commit {run['commit'][:12]}")
        elif files:
            changes.append(f"code since commit {run['commit'][:12]}: {', '.join(files.splitlines())}")
    return changes


def _monday(day: date) -> date:
    return day - timedelta(days=day.weekday())


def _to_freeze(state_dir: Path, on: date, dry_run: bool) -> dict[str, Any]:
    """What a start on `on` would write to run.json; Refused when it may not start."""
    today = datetime.now(climb.ICT).date()
    if recorded_run(state_dir) is not None:
        raise Refused(f"a paper run already exists in {state_dir}")
    if dry_run and on > LAST_IN_SAMPLE:
        raise Refused(f"a dry run must start on or before {LAST_IN_SAMPLE}")
    if not dry_run and on < today:
        raise Refused(f"{on} is in the past: a paper run cannot be back-dated")
    champion = climb.load_pinned(climb.CHAMPION_PATH, climb.CHAMPION_SHA256)
    return {
        "label": "unproven", "dry_run": dry_run, "champion": champion.name, "sha256": climb.CHAMPION_SHA256,
        "params": champion.DEFAULTS, "cost": COST, "rates": asdict(COSTS[COST]), "commit": _git("rev-parse", "HEAD"),
        "unsaved": (_git("diff", "--name-only", "HEAD", "--", "src/vnq") or "").splitlines(), "start": on.isoformat(),
        "end": ((pd.Timestamp(on) + pd.DateOffset(years=1)).date() - timedelta(days=1)).isoformat(),
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def preview(state_dir: Path, store: Store, on: date) -> tuple[dict[str, Any], str]:
    """What `start` would freeze, and how fresh prices are now. Writes nothing."""
    run = _to_freeze(state_dir, on, dry_run=False)
    try:
        return run, f"complete to {_last_session(store, datetime.now(climb.ICT).date())}"
    except Refused as exc:
        return run, str(exc)


def start(state_dir: Path, store: Store, on: date, *, dry_run: bool = False) -> dict[str, Any]:
    """Freeze the champion and its settings for 12 months from `on`."""
    run = _to_freeze(state_dir, on, dry_run)
    _last_session(store, on if dry_run else datetime.now(climb.ICT).date())
    path = Path(state_dir) / "run.json"
    write_whole(path, lambda part: part.write_text(json.dumps(run, indent=1), encoding="utf-8"))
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
    fresh = date.fromisoformat(rows[-1]["as_of"]) + timedelta(days=1) if rows else begin
    accepted = {date.fromisoformat(hole["day"]): hole for hole in accepted_holes(state_dir)}
    last = _last_session(store, min(on, end), since=fresh, accepted=frozenset(accepted))
    if last < begin or (rows and last <= date.fromisoformat(rows[-1]["as_of"])):
        return None

    factory = panel_market_factory(store, last)
    config = trials.TrialConfig(champion.name, run["params"], begin, last, cost=run["cost"])
    with climb.registered(champion):
        result = trials.run(config, store, trials_path=state_dir / "paper_trials.tsv", market_factory=factory)
    nav = 100 * result.nav / result.nav.iloc[0]
    market = factory(store.as_of(datetime.combine(last, time(15), tzinfo=climb.ICT)))
    prices = market.series("E1VFVN30", begin, last)
    etf = 100 * (1 - COSTS[run["cost"]].buy_comm) * prices / prices.iloc[0]
    moved = [abs(float(line[date.fromisoformat(r["as_of"])]) - r[name])
             for r in rows for name, line in (("strategy", nav), ("etf", etf))]
    since = _monday(date.fromisoformat(rows[-1]["as_of"])) + timedelta(days=7) if rows else _monday(begin)
    quiet = [d.date().isoformat() for d in pd.bdate_range(fresh, last) if d.date() not in {*prices.index, *accepted}]
    named = {hole["day"] for r in rows for hole in r.get("accepted", [])}
    skipped = {_monday(day) for day in nav.index if since <= day < _monday(last)}
    row = {
        "as_of": last.isoformat(), "recorded_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "strategy": round(float(nav.iloc[-1]), 4), "etf": round(float(etf.iloc[-1]), 4),
        "drawdown": round(float((nav / nav.cummax() - 1).min()), 4), "restated": round(max(moved, default=0.0), 4),
        "missed_weeks": len(skipped), "no_prices": quiet,
        "accepted": [accepted[day] for day in sorted(accepted) if day <= min(on, end) and accepted[day]["day"] not in named], "changes": _changes(run),
        "exposure": exposure.split(nav, market, int(run["params"]["top_n"])),
    }
    if weekly_rows(state_dir) != rows:
        return None  # a second job recorded this session while this one was replaying
    lines = "".join(json.dumps(r) + "\n" for r in [*rows, row])
    write_whole(state_dir / "weekly.jsonl", lambda part: part.write_text(lines, encoding="utf-8"))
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
