"""vnq.report.collect: gather backtest data for the visual report (bt-contract).

Runs the three registered strategies in-sample through ``vnq.trials.run``
(the only way a simulation may run), adds the market/fund benchmarks from
``vnq.bench`` plus VNINDEX, and shapes everything into the JSON-able dict
defined in ``research/lanes/bt-contract.md``: a weekly grid sampled from daily series
rebased to 1.0, daily-computed metrics, calendar-year returns, cost
sensitivity read back from the trial log, and G0 pass/fail counts parsed
from the gate reports (numbers from those reports are never copied).

In-sample only (DEC-007): ``end >= 2025-01-01`` raises ``ValueError``
before anything runs, and every series is sliced to ``<= end``.
"""

import json
import math
import re
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import TYPE_CHECKING

import pandas as pd

from vnq.bench import FUNDS, blend, fund_series
from vnq.market import Market
from vnq.trials import TrialConfig, history, run

if TYPE_CHECKING:
    from vnq.store import Store

ICT = timezone(timedelta(hours=7), "ICT")
_OOS_START = date(2025, 1, 1)

# (strategy id, default params, display label) - params are the canonical
# defaults also used to recognise rows in the trial log for "costs".
_STRATEGY_SPECS: tuple[tuple[str, dict, str], ...] = (
    ("c1_etf_trend", {}, "C1 ETF trend"),
    ("c2_mom_lowvol", {"top_n": 50, "n_hold": 20}, "C2 momentum low-vol"),
    ("c3_quality_value", {}, "C3 low-vol (price only)"),
)
_DEFAULT_PARAMS: dict[str, dict] = {sid: dict(params) for sid, params, _ in _STRATEGY_SPECS}
_GATE_FILES: tuple[tuple[str, str], ...] = (
    ("c1_etf_trend", "g0-c1.md"),
    ("c2_mom_lowvol", "g0-c2.md"),
)
_ETF_ID = "E1VFVN30"
_INDEX_ID = "VNINDEX"


def _as_date(value) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return pd.Timestamp(value).date()


def _json_float(value) -> float | None:
    """Finite float for JSON, else None (the contract forbids NaN)."""
    if value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number):
        return None
    return number


def _is_truthy(value) -> bool:
    if value is None:
        return False
    try:
        if pd.isna(value):
            return False
    except (TypeError, ValueError):
        pass
    if isinstance(value, bool) or type(value).__name__ == "bool_":
        return bool(value)
    if isinstance(value, (int, float)):
        return value != 0
    return str(value).strip().lower() in ("true", "1", "yes", "y", "t")


def _clean_daily(series, start: date, end: date) -> pd.Series:
    """Daily float series indexed by `date`, sliced to [start, end], deduped."""
    if series is None or len(series) == 0:
        return pd.Series(dtype=float, index=pd.Index([], name="date"))
    values = pd.to_numeric(series, errors="coerce")
    dates = []
    kept = []
    for stamp, value in zip(series.index, values, strict=True):
        try:
            if stamp is None or pd.isna(stamp):
                continue
            day = _as_date(stamp)
        except (TypeError, ValueError):
            continue
        if day < start or day > end:
            continue
        number = float(value) if not pd.isna(value) else float("nan")
        if not math.isfinite(number):
            continue
        dates.append(day)
        kept.append(number)
    out = pd.Series(kept, index=pd.Index(dates, name="date"), dtype=float)
    out = out[~out.index.duplicated(keep="last")].sort_index()
    return out


def _is_flat(clean: pd.Series) -> bool:
    if len(clean) == 0:
        return True
    values = clean.to_numpy(dtype=float)
    scale = max(1.0, abs(float(values[0])))
    return bool(float(values.max() - values.min()) <= 1e-12 * scale)


def _metrics_daily(clean: pd.Series) -> dict:
    """cagr/vol/sharpe/mdd/total_return from DAILY data (engine conventions)."""
    if len(clean) == 0:
        return {
            "cagr": None,
            "vol": None,
            "sharpe": None,
            "mdd": None,
            "total_return": None,
            "first_date": None,
        }
    first = float(clean.iloc[0])
    last = float(clean.iloc[-1])
    total_return = last / first - 1.0 if first != 0 else None
    years = (clean.index[-1] - clean.index[0]).days / 365.25
    cagr = 0.0
    if years > 0 and first > 0 and last > 0:
        cagr = (last / first) ** (1.0 / years) - 1.0
    # Weekly returns for every series: some funds price weekly, so annualising
    # raw observations by sqrt(252) would inflate their vol and Sharpe.
    stamped = pd.Series(clean.to_numpy(dtype=float), index=pd.to_datetime(list(clean.index)))
    returns = stamped.resample("W").last().dropna().pct_change().dropna()
    vol = 0.0
    sharpe = 0.0
    if len(returns) >= 2:
        std = float(returns.std(ddof=1))
        if std > 0 and math.isfinite(std):
            vol = std * math.sqrt(52.0)
            sharpe = float(returns.mean()) / std * math.sqrt(52.0)
    drawdown = clean / clean.cummax() - 1.0
    mdd = float(drawdown.min()) if len(drawdown) else 0.0
    return {
        "cagr": _json_float(cagr),
        "vol": _json_float(vol),
        "sharpe": _json_float(sharpe),
        "mdd": _json_float(mdd),
        "total_return": _json_float(total_return),
        "first_date": clean.index[0].isoformat(),
    }


def _annual_returns(clean: pd.Series) -> dict[str, float | None]:
    """Calendar-year returns: last value of the year over the prior close."""
    out: dict[str, float | None] = {}
    if len(clean) == 0:
        return out
    dates = list(clean.index)
    values = [float(v) for v in clean.to_numpy(dtype=float)]
    for year in sorted({d.year for d in dates}):
        in_year = [v for d, v in zip(dates, values, strict=True) if d.year == year]
        prior = [v for d, v in zip(dates, values, strict=True) if d.year < year]
        base = prior[-1] if prior else in_year[0]
        out[str(year)] = _json_float(in_year[-1] / base - 1.0) if base != 0 else None
    return out


def _weekly_grid(daily_series: list[pd.Series]) -> list[date]:
    """Last trading day of each ISO week present across the daily series."""
    last_by_week: dict[tuple[int, int], date] = {}
    for series in daily_series:
        for day in series.index:
            iso = day.isocalendar()
            key = (int(iso[0]), int(iso[1]))
            if key not in last_by_week or day > last_by_week[key]:
                last_by_week[key] = day
    return sorted(last_by_week.values())


def _series_entry(
    series_id: str, label: str, kind: str, clean: pd.Series, grid: list[date]
) -> dict | None:
    if len(clean) == 0:
        return None
    first = float(clean.iloc[0])
    if not math.isfinite(first) or first == 0.0:
        return None
    rebased = clean / first
    grid_index = pd.Index(grid, name="date")
    # Sample daily -> weekly first, then rebase the weekly series so its
    # first non-null plotted point is exactly 1.0 (bt-contract). Metrics
    # and annual returns below still come from the daily series.
    weekly_sampled = clean.reindex(grid_index, method="ffill")
    weekly_first = weekly_sampled.dropna()
    if len(weekly_first) == 0:
        return None
    weekly_nav = weekly_sampled / float(weekly_first.iloc[0])
    weekly_dd = weekly_nav / weekly_nav.cummax() - 1.0
    return {
        "id": series_id,
        "label": label,
        "kind": kind,
        "nav": [_json_float(v) for v in weekly_nav],
        "dd": [_json_float(v) for v in weekly_dd],
        "metrics": _metrics_daily(clean),
        "annual": _annual_returns(rebased),
    }


def _parse_date_cell(value) -> date | None:
    if value is None:
        return None
    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass
    try:
        return _as_date(value)
    except (TypeError, ValueError):
        return None


def _collect_costs(trials_path: Path, start: date, end: date) -> list[dict]:
    """Latest history row per (strategy, cost) for this window/default params."""
    try:
        hist = history(Path(trials_path))
    except Exception:
        return []
    if hist is None or len(hist) == 0:
        return []
    needed = {"strategy", "params_json", "start", "end", "cost", "touches_oos"}
    if not needed.issubset({str(c) for c in hist.columns}):
        return []
    latest: dict[tuple[str, str], dict] = {}
    for _, row in hist.iterrows():
        strategy = str(row["strategy"])
        if strategy not in _DEFAULT_PARAMS:
            continue
        if _parse_date_cell(row["start"]) != start or _parse_date_cell(row["end"]) != end:
            continue
        if _is_truthy(row["touches_oos"]):
            continue
        raw_params = row["params_json"]
        try:
            params = json.loads(raw_params) if isinstance(raw_params, str) else raw_params
        except (json.JSONDecodeError, TypeError):
            continue
        if not isinstance(params, dict) or params != _DEFAULT_PARAMS[strategy]:
            continue
        cost = str(row["cost"])
        latest[(strategy, cost)] = {
            "strategy": strategy,
            "cost": cost,
            "cagr": _json_float(row.get("cagr")),
            "sharpe": _json_float(row.get("sharpe")),
            "mdd": _json_float(row.get("mdd")),
        }
    out: list[dict] = []
    for strategy, _params, _label in _STRATEGY_SPECS:
        for cost in sorted({c for (s, c) in latest if s == strategy}):
            out.append(latest[(strategy, cost)])
    return out


_PASSED_RE = re.compile(r"Passed \(all criteria must hold\)\s*:\s*(YES|NO)\b", re.IGNORECASE)


def _parse_gate_file(path: Path, strategy: str) -> dict | None:
    """Pass/fail + failed criterion names only; no report numbers are copied."""
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8", errors="replace")
    match = _PASSED_RE.search(text)
    rows: list[tuple[str, bool]] = []
    in_criteria = False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("##"):
            in_criteria = stripped.lower().startswith("## criteria")
            continue
        if not in_criteria or not stripped.startswith("|"):
            continue
        parts = stripped.split("|")
        if parts and parts[0].strip() == "":
            parts = parts[1:]
        if parts and parts[-1].strip() == "":
            parts = parts[:-1]
        cells = [c.strip() for c in parts]
        if len(cells) < 4:
            continue
        if cells[0].lower() == "criterion":
            continue
        if re.fullmatch(r":?-{2,}:?", cells[0]):
            continue
        verdict = cells[3].lower()
        if verdict not in ("yes", "no"):
            continue
        rows.append((cells[0], verdict == "yes"))
    if match is not None:
        passed = match.group(1).upper() == "YES"
    elif rows:
        passed = all(ok for _name, ok in rows)
    else:
        passed = False
    return {
        "strategy": strategy,
        "passed": bool(passed),
        "criteria_passed": sum(1 for _name, ok in rows if ok),
        "criteria_total": len(rows),
        "failed": [name for name, ok in rows if not ok],
    }


def _collect_gate(reports_dir: Path) -> list[dict]:
    gate = []
    for strategy, filename in _GATE_FILES:
        entry = _parse_gate_file(Path(reports_dir) / filename, strategy)
        if entry is not None:
            gate.append(entry)
    return gate


def _benchmark_market(store: "Store", end: date, market_factory) -> object:
    factory = market_factory if market_factory is not None else Market
    # +5 days at the close mirrors the G0 CLI evaluation market: fund NAVs are
    # known a day or more after their nav_date. Series are still sliced to
    # <= end below, so nothing dated after `end` can enter the report.
    as_of = datetime.combine(end + timedelta(days=5), time(15, 0), tzinfo=ICT)
    return factory(store.as_of(as_of))


def _store_label(root: Path) -> str:
    """POSIX store path, relative to cwd when inside it so tracked reports omit local paths."""
    try:
        return root.resolve().relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        return root.as_posix()


def collect(
    store: "Store",
    *,
    trials_path: Path,
    reports_dir: Path,
    start: date = date(2016, 1, 1),
    end: date = date(2024, 12, 31),
    cost: str = "ssi",
    market_factory=None,
) -> dict:
    """Collect the bt-contract dict for [start, end] (in-sample only, DEC-007)."""
    if end >= _OOS_START:
        raise ValueError(
            f"end {end.isoformat()} touches out-of-sample (>= {_OOS_START.isoformat()}); "
            "report windows must stay in-sample (DEC-007)"
        )
    if end < start:
        raise ValueError(f"end {end.isoformat()} is before start {start.isoformat()}")
    trials_path = Path(trials_path)
    reports_dir = Path(reports_dir)

    entries: list[tuple[str, str, str, pd.Series]] = []
    skipped: list[dict] = []

    for strategy_id, params, label in _STRATEGY_SPECS:
        config = TrialConfig(
            strategy=strategy_id, params=dict(params), start=start, end=end, cost=cost
        )
        try:
            result = run(config, store, trials_path=trials_path, market_factory=market_factory)
        except Exception as exc:
            reason = str(exc).strip() or type(exc).__name__
            skipped.append({"id": strategy_id, "reason": reason})
            continue
        clean = _clean_daily(result.nav, start, end)
        if _is_flat(clean):
            skipped.append(
                {"id": strategy_id, "reason": "flat NAV: never took a position"}
            )
            continue
        entries.append((strategy_id, label, "strategy", clean))

    try:
        market = _benchmark_market(store, end, market_factory)
    except Exception:
        market = None
    if market is not None:
        try:
            funds = fund_series(market, start, end) or {}
        except Exception:
            funds = {}
        if _ETF_ID in funds:
            entries.append(
                (_ETF_ID, "VN30 ETF (E1VFVN30)", "etf", _clean_daily(funds[_ETF_ID], start, end))
            )
        try:
            index_series = _clean_daily(market.series(_INDEX_ID, start, end), start, end)
        except Exception:
            index_series = pd.Series(dtype=float, index=pd.Index([], name="date"))
        if len(index_series):
            entries.append((_INDEX_ID, "VNINDEX", "index", index_series))
        for fund in FUNDS:
            if fund in funds:
                entries.append(
                    (fund, f"{fund} fund", "fund", _clean_daily(funds[fund], start, end))
                )
        for include_dcde, blend_id, blend_label in (
            (True, "blend_with_dcde", "Fund blend (with DCDE)"),
            (False, "blend_no_dcde", "Fund blend (without DCDE)"),
        ):
            try:
                blend_clean = _clean_daily(
                    blend(market, start, end, include_dcde=include_dcde), start, end
                )
            except Exception:
                blend_clean = pd.Series(dtype=float, index=pd.Index([], name="date"))
            if len(blend_clean):
                entries.append((blend_id, blend_label, "blend", blend_clean))

    grid = _weekly_grid([clean for _id, _label, _kind, clean in entries])
    series_out = []
    for series_id, label, kind, clean in entries:
        entry = _series_entry(series_id, label, kind, clean, grid)
        if entry is not None:
            series_out.append(entry)

    return {
        "meta": {
            "generated": datetime.now(timezone.utc).isoformat(),
            "start": start.isoformat(),
            "end": end.isoformat(),
            "cost": cost,
            "store": _store_label(store.root),
            # covers this run's store only; costs and G0 badges come from trials.tsv and reports/g0-*.md
            "clean_data": store.root.name == "honest",
        },
        "dates": [day.isoformat() for day in grid],
        "series": series_out,
        "costs": _collect_costs(trials_path, start, end),
        "gate": _collect_gate(reports_dir),
        "skipped": skipped,
    }
