"""vnq.report.html: render(data) -> one self-contained visual HTML page.

Pure function, standard library only, no I/O. Data follows research/lanes/bt-contract.md and
is embedded as JSON in a ``<script type="application/json">`` block (with
``</`` escaped). Charts are hand-written vanilla JS drawing inline SVG.
Mostly visuals: visible prose stays well under 80 words (labels not counted).
"""

import html as _html
import json
import math
from typing import Any

from vnq.report._assets import PAGE_CSS, PAGE_JS

__all__ = ["render"]

# Okabe-Ito plus extended colour-blind-safe hues, in series order.
PALETTE = [
    "#0072B2", "#D55E00", "#009E73", "#CC79A7", "#332288", "#8A6500",
    "#AA4499", "#44AA99", "#DD6677", "#6699CC", "#937860", "#4A7A3A",
]

SOURCES = [
    ("Fund NAVs", "https://fmarket.vn", "fmarket.vn"),
    ("Stock prices", "https://finance.vietstock.vn", "finance.vietstock.vn"),
    ("Stock prices", "https://dchart-api.vndirect.com.vn", "dchart-api.vndirect.com.vn"),
    ("ETF prices", "https://cafef.vn", "cafef.vn"),
]

KIND_FOOTNOTES = {
    "strategy": (2, 3),
    "fund": (1,),
    "blend": (1,),
    "etf": (4,),
    "index": (2, 3),
}

COST_ORDER = {"ssi": 0, "tcbs": 1, "retail": 2}


def _clean(obj: Any) -> Any:
    """Deep-copy JSON-able data, replacing non-finite floats with None."""
    if isinstance(obj, dict):
        return {str(k): _clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_clean(v) for v in obj]
    if isinstance(obj, float):
        return obj if math.isfinite(obj) else None
    if obj is None or isinstance(obj, (str, int, bool)):
        return obj
    return str(obj)


def _num(value: Any) -> float | None:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value) if math.isfinite(float(value)) else None
    if isinstance(value, str):
        try:
            parsed = float(value)
        except ValueError:
            return None
        return parsed if math.isfinite(parsed) else None
    return None


def _esc(value: Any) -> str:
    return _html.escape(str(value), quote=True)


def _pct(value: float | None, *, signed: bool = False) -> str:
    if value is None:
        return "—"
    return f"{value * 100:+.1f}%" if signed else f"{value * 100:.1f}%"


def _fmt2(value: float | None) -> str:
    return "—" if value is None else f"{value:.2f}"


def _series_list(data: dict) -> list[dict]:
    raw = data.get("series")
    if not isinstance(raw, list):
        return []
    return [s if isinstance(s, dict) else {} for s in raw]


def _label(series: dict) -> str:
    for key in ("label", "id"):
        value = series.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return "Series"


def _kind(series: dict) -> str:
    value = series.get("kind")
    return value.strip().lower() if isinstance(value, str) else ""


def _metrics(series: dict) -> dict:
    metrics = series.get("metrics")
    return metrics if isinstance(metrics, dict) else {}


def _cagr(series: dict) -> float | None:
    return _num(_metrics(series).get("cagr"))


def _best(series_list: list[dict], kind: str) -> dict | None:
    candidates = [s for s in series_list if _kind(s) == kind and _cagr(s) is not None]
    if not candidates:
        return None
    return max(candidates, key=lambda s: _cagr(s) or 0.0)


def _find(series_list: list[dict], kind: str, needle: str) -> dict | None:
    candidates = [s for s in series_list if _kind(s) == kind]
    if not candidates:
        return None
    for s in candidates:
        if needle.upper() in (_label(s) + " " + str(s.get("id", ""))).upper():
            return s
    return candidates[0]


def _full_history(series: dict) -> bool:
    nav = series.get("nav")
    return not isinstance(nav, list) or any(_num(v) is not None for v in nav[:5])


def _mark_short_histories(data: dict) -> dict:
    dates = data.get("dates") or []
    out = []
    for s in data.get("series") or []:
        if isinstance(s, dict) and not _full_history(s):
            first = next((d for d, v in zip(dates, s["nav"]) if _num(v) is not None), None)
            if first:
                s = {**s, "label": f"{_label(s)} (from {str(first)[:4]})"}
        out.append(s)
    return {**data, "series": out}


def _warnings_html(data: dict) -> str:
    """Weekly moves over 20% are almost always price-data faults; show them."""
    dates = data.get("dates") or []
    found = []
    for s in _series_list(data):
        if _kind(s) not in ("fund", "etf", "index"):
            continue
        nav = [_num(v) for v in s.get("nav") or []]
        for day, prev, cur in zip(dates[1:], nav, nav[1:]):
            if prev and cur and abs(cur / prev - 1) > 0.2:
                note = " (C1 trades it)" if _kind(s) == "etf" else ""
                found.append(f"{_label(s)} {_pct_whole(cur / prev - 1)} in week of {day}{note}")
    if not found:
        return ""
    items = "".join(f"<li>{_esc(f)}</li>" for f in found)
    return (
        '<div style="margin:12px 0;padding:10px 14px;border:1px solid #c98a00;border-radius:10px">'
        f'<strong>⚠ Data warning: suspect price jumps</strong><ul style="margin:6px 0 0">{items}</ul></div>'
    )


def _pct_whole(value: float) -> str:
    return f"{value * 100:+.0f}%"


def _years(data: dict) -> tuple[str, str]:
    meta = data.get("meta") if isinstance(data.get("meta"), dict) else {}
    start = meta.get("start") if isinstance(meta.get("start"), str) else ""
    end = meta.get("end") if isinstance(meta.get("end"), str) else ""
    sy = start[:4] if len(start) >= 4 and start[:4].isdigit() else ""
    ey = end[:4] if len(end) >= 4 and end[:4].isdigit() else ""
    dates = data.get("dates") if isinstance(data.get("dates"), list) else []
    str_dates = [d for d in dates if isinstance(d, str) and len(d) >= 4 and d[:4].isdigit()]
    if not sy and str_dates:
        sy = str_dates[0][:4]
    if not ey and str_dates:
        ey = str_dates[-1][:4]
    return sy, ey


def _fn_sup(kinds: set[str]) -> str:
    numbers = sorted({n for kind in kinds for n in KIND_FOOTNOTES.get(kind, ())})
    if not numbers:
        return ""
    return f'<sup class="fn">{",".join(str(n) for n in numbers)}</sup>'


def _tiles_html(series_list: list[dict]) -> str:
    entries = [
        ("Best strategy", _best(series_list, "strategy")),
        ("E1VFVN30", _find(series_list, "etf", "E1VFVN30")),
        ("Best fund", _best([s for s in series_list if _full_history(s)], "fund")),
        ("VNINDEX", _find(series_list, "index", "VNINDEX")),
    ]
    tiles = []
    for label, found in entries:
        value = _pct(_cagr(found), signed=True) if found is not None else "—"
        sub = _esc(_label(found)) if found is not None else "—"
        tiles.append(
            '<div class="tile">'
            f'<span class="tlabel">{_esc(label)}</span>'
            f'<span class="tval">{_esc(value)}</span>'
            f'<span class="tsub">{sub}</span>'
            "</div>"
        )
    return "".join(tiles)


def _gate_html(data: dict, series_list: list[dict]) -> str:
    gate = data.get("gate")
    if not isinstance(gate, list) or not gate:
        return ""
    labels = {}
    for s in series_list:
        sid = s.get("id")
        if isinstance(sid, str) and sid not in labels:
            labels[sid] = _label(s)
    items = []
    for entry in gate:
        if not isinstance(entry, dict):
            continue
        sid = entry.get("strategy") if isinstance(entry.get("strategy"), str) else ""
        name = labels.get(sid) or sid or _label(entry)
        passed_raw = entry.get("passed")
        cp = _num(entry.get("criteria_passed"))
        ct = _num(entry.get("criteria_total"))
        failed = entry.get("failed") if isinstance(entry.get("failed"), list) else []
        if isinstance(passed_raw, bool):
            passed = passed_raw
        elif cp is not None and ct is not None:
            passed = cp >= ct
        else:
            passed = not failed
        count = f" {int(cp)}/{int(ct)}" if cp is not None and ct is not None else ""
        badge = ("PASS" if passed else "FAIL") + count
        cls = "gate-pass" if passed else "gate-fail"
        title = ""
        if failed:
            title = f' title="Failed: {_esc(", ".join(str(f) for f in failed))}"'
        items.append(
            '<span class="gate-item">'
            f'<span class="gate-name">{_esc(name)}</span>'
            f'<span class="gate-badge {cls}"{title}>{_esc(badge)}</span>'
            "</span>"
        )
    if not items:
        return ""
    return f'<div class="gate-row">{"".join(items)}</div>'


def _heatmap_html(series_list: list[dict]) -> str:
    years: set[str] = set()
    for s in series_list:
        annual = s.get("annual") if isinstance(s.get("annual"), dict) else {}
        for key in annual:
            text = str(key)
            if len(text) >= 4 and text[:4].isdigit():
                years.add(text[:4])
    ordered = sorted(years)
    head = "".join(f'<th scope="col">{_esc(y)}</th>' for y in ordered)
    rows = []
    for s in series_list:
        annual = s.get("annual") if isinstance(s.get("annual"), dict) else {}
        by_year = {str(k)[:4]: v for k, v in annual.items() if str(k)[:4].isdigit()}
        cells = [f'<th scope="row">{_esc(_label(s))}</th>']
        for year in ordered:
            value = _num(by_year.get(year))
            if value is None:
                cells.append('<td class="heat-empty">—</td>')
            else:
                alpha = min(0.82, 0.12 + abs(value) * 1.8)
                cls = "heat-pos" if value >= 0 else "heat-neg"
                cells.append(
                    f'<td class="{cls}" style="--a:{alpha:.2f}">{_esc(_pct(value, signed=True))}</td>'
                )
        rows.append("<tr>" + "".join(cells) + "</tr>")
    if not rows:
        rows = ['<tr><td class="heat-empty">—</td></tr>']
    return (
        '<div class="scroll-x"><table class="heatmap"><thead><tr>'
        '<th scope="col"><span class="sort-btn">Series</span></th>'
        f"{head}</tr></thead><tbody>{''.join(rows)}</tbody></table></div>"
    )


def _leaderboard_html(series_list: list[dict]) -> str:
    decorated = list(enumerate(series_list))

    def sort_key(item: tuple[int, dict]) -> tuple[int, float]:
        value = _cagr(item[1])
        return (0, -value) if value is not None else (1, 0.0)

    decorated.sort(key=sort_key)
    positives = [v for v in (_cagr(s) for s in series_list) if v is not None and v > 0]
    max_cagr = max(positives) if positives else 0.0
    rows = []
    for rank, (idx, s) in enumerate(decorated, start=1):
        metrics = _metrics(s)
        cagr = _cagr(s)
        mdd = _num(metrics.get("mdd"))
        width = (cagr / max_cagr * 100.0) if cagr is not None and cagr > 0 and max_cagr > 0 else 0.0
        color = PALETTE[idx % len(PALETTE)]
        rows.append(
            "<tr"
            f' data-cagr="{"" if cagr is None else cagr}"'
            f' data-sharpe="{"" if _num(metrics.get("sharpe")) is None else _num(metrics.get("sharpe"))}"'
            f' data-mdd="{"" if mdd is None else mdd}"'
            f' data-label="{_esc(_label(s).lower())}">'
            f'<td class="rank">{rank}</td>'
            f'<td class="series-name">{_esc(_label(s))}</td>'
            f'<td><span class="bar-track"><span class="bar-fill" '
            f'style="width:{width:.1f}%;background:{color}"></span></span>'
            f"{_esc(_pct(cagr, signed=True))}</td>"
            f"<td>{_esc(_fmt2(_num(metrics.get('sharpe'))))}</td>"
            f"<td>{_esc(_pct(mdd))}</td>"
            "</tr>"
        )
    if not rows:
        rows = ['<tr><td colspan="5" class="heat-empty">—</td></tr>']
    return (
        '<div class="scroll-x"><table class="leaderboard" id="leaderboard-table">'
        '<colgroup><col style="width:30px"><col style="width:32%"><col style="width:28%">'
        '<col style="width:16%"><col style="width:19%"></colgroup>'
        "<thead><tr>"
        '<th scope="col">#</th>'
        '<th scope="col"><button type="button" class="sort-btn" data-sort="label">'
        'Series<span class="arrow" aria-hidden="true"></span></button></th>'
        '<th scope="col" aria-sort="descending"><button type="button" class="sort-btn" data-sort="cagr">'
        'CAGR<span class="arrow" aria-hidden="true">▼</span></button></th>'
        '<th scope="col"><button type="button" class="sort-btn" data-sort="sharpe">'
        'Sharpe<span class="arrow" aria-hidden="true"></span></button></th>'
        '<th scope="col"><button type="button" class="sort-btn" data-sort="mdd">'
        'MaxDD<span class="arrow" aria-hidden="true"></span></button></th>'
        "</tr></thead>"
        f"<tbody>{''.join(rows)}</tbody></table></div>"
    )


def _costs_html(data: dict, series_list: list[dict]) -> tuple[str, set[str]]:
    costs = data.get("costs")
    if not isinstance(costs, list) or not costs:
        return "", set()
    by_id = {}
    for idx, s in enumerate(series_list):
        sid = s.get("id")
        if isinstance(sid, str) and sid not in by_id:
            by_id[sid] = (idx, s)
    grouped: dict[str, list[tuple[int, dict]]] = {}
    order: list[str] = []
    for pos, entry in enumerate(costs):
        if not isinstance(entry, dict):
            continue
        sid = entry.get("strategy") if isinstance(entry.get("strategy"), str) else ""
        if sid not in grouped:
            grouped[sid] = []
            order.append(sid)
        grouped[sid].append((pos, entry))
    if not grouped:
        return "", set()
    # series order first, then unknown strategies in appearance order
    rank = {sid: pos for pos, sid in enumerate(order)}
    order.sort(key=lambda sid: (0, by_id[sid][0]) if sid in by_id else (1, rank[sid]))
    values = [
        v
        for entries in grouped.values()
        for _, e in entries
        if (v := _num(e.get("cagr"))) is not None
    ]
    max_abs = max((abs(v) for v in values), default=0.0)
    kinds: set[str] = set()
    blocks = []
    for sid in order:
        idx, found = by_id.get(sid, (0, None))
        if found is not None:
            kinds.add(_kind(found))
            name = _label(found)
            color = PALETTE[idx % len(PALETTE)]
        else:
            kinds.add("strategy")
            name = sid or "—"
            color = PALETTE[0]
        entries = sorted(
            grouped[sid],
            key=lambda p: (COST_ORDER.get(str(p[1].get("cost", "")).lower(), 99), p[0]),
        )
        rows = []
        for _, entry in entries:
            cost_name = entry.get("cost") if isinstance(entry.get("cost"), str) else "—"
            value = _num(entry.get("cagr"))
            width = (abs(value) / max_abs * 100.0) if value is not None and max_abs > 0 else 0.0
            fill_bg = color if value is None or value >= 0 else "var(--bad)"
            rows.append(
                '<div class="cost-row">'
                f'<span>{_esc(cost_name)}</span>'
                f'<span class="cost-track"><span class="cost-fill" '
                f'style="width:{width:.1f}%;background:{fill_bg}"></span></span>'
                f'<span class="cost-val">{_esc(_pct(value, signed=True))}</span>'
                "</div>"
            )
        blocks.append(f"<h3>{_esc(name)}</h3>{''.join(rows)}")
    return "".join(blocks), kinds


def _skipped_html(data: dict) -> str:
    skipped = data.get("skipped")
    if not isinstance(skipped, list) or not skipped:
        return ""
    items = []
    for entry in skipped:
        if not isinstance(entry, dict):
            continue
        sid = entry.get("id") if isinstance(entry.get("id"), str) else ""
        reason = entry.get("reason") if isinstance(entry.get("reason"), str) else ""
        if not sid and not reason:
            continue
        text = _esc(sid)
        if reason:
            text += f" — {_esc(reason)}"
        items.append(f"<li>{text}</li>")
    if not items:
        return ""
    return (
        '<div class="skipped"><span class="fn-label">Skipped</span>'
        f"<ul>{''.join(items)}</ul></div>"
    )


def _store_meta(data: dict) -> tuple[str | None, bool]:
    meta = data.get("meta") if isinstance(data.get("meta"), dict) else {}
    raw_store = meta.get("store")
    store = raw_store.strip() if isinstance(raw_store, str) and raw_store.strip() else None
    return store, meta.get("clean_data") is True


def _superseded_html(store: str | None, is_clean: bool) -> str:
    if is_clean:
        return ""
    store_text = store or "unknown"
    return (
        '<div class="superseded" id="superseded-banner">'
        "<strong>Old report (superseded):</strong> "
        f"generated without the clean-data marker (store: {_esc(store_text)}). "
        "Do not rely on these returns."
        "</div>\n"
    )


def render(data: dict) -> str:
    """Render the bt-contract dict as one self-contained HTML page."""
    cleaned = _mark_short_histories(_clean(data if isinstance(data, dict) else {}))
    series_list = _series_list(cleaned)
    kinds = {_kind(s) for s in series_list}
    sy, ey = _years(cleaned)
    span = f"{sy}-{ey}" if sy and ey else ""
    store_name, is_clean = _store_meta(cleaned)
    store_label = f"Store: {store_name or 'unknown'}"
    base_sub = f"Backtest {span}, net of costs" if span else "Backtest, net of costs"
    subtitle = f"{base_sub} · {store_label}"
    title = f"Vietnam backtest {span}" if span else "Vietnam backtest"
    cover = f"cover {span} and are shown net of costs" if span else "and are shown net of costs"
    search_text = (
        "Backtested Vietnam strategies are compared with VNINDEX, the VN30 ETF and equity funds. "
        f"Growth, drawdown, calendar-year returns, rankings and cost sensitivity {cover}."
    )
    payload = json.dumps(cleaned, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    payload = payload.replace("</", "<\\/")
    css = PAGE_CSS
    js = PAGE_JS.replace("__PALETTE__", json.dumps(PALETTE))
    sup_all = _fn_sup(kinds)
    costs_body, cost_kinds = _costs_html(cleaned, series_list)
    costs_section = ""
    if costs_body:
        costs_section = (
            '<section class="card" id="costs">'
            f'<div class="card-head"><h2>Costs{_fn_sup(cost_kinds)}</h2></div>'
            f"{costs_body}</section>"
        )
    sources = "".join(
        f'<li>{_esc(label)} — <a href="{_esc(url)}">{_esc(text)}</a></li>'
        for label, url, text in SOURCES
    )
    return (
        "<!DOCTYPE html>\n"
        '<html lang="en">\n<head>\n'
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{_esc(title)}</title>\n"
        f'<meta name="claude:search" content="{_esc(search_text)}">\n'
        f"<style>\n{css}\n</style>\n</head>\n<body>\n"
        '<main class="wrap">\n'
        '<header class="head"><div>'
        "<h1>Vietnam backtest</h1>"
        f'<p class="subtitle">{_esc(subtitle)}</p>'
        "</div>"
        '<button id="theme-toggle" class="icon-btn" type="button" '
        'aria-label="Toggle theme" title="Toggle theme">◐</button>'
        "</header>\n"
        f"{_superseded_html(store_name, is_clean)}"
        '<section id="tiles" aria-label="Verdict">'
        f'<div class="tiles">{_tiles_html(series_list)}</div>'
        f"{_gate_html(cleaned, series_list)}"
        f"{_warnings_html(cleaned)}"
        "</section>\n"
        '<div id="legend" class="legend" aria-label="Series"></div>\n'
        '<section class="card" id="growth">'
        '<div class="card-head"><h2>Growth of 1' + sup_all + "</h2>"
        '<div class="section-tools"><button id="log-toggle" class="seg-btn" type="button" '
        'aria-pressed="false">Log</button></div></div>'
        '<div class="chart-wrap"><div id="growth-chart" class="chart"></div>'
        '<div id="growth-tooltip" class="tooltip" hidden></div></div>'
        "</section>\n"
        '<section class="card" id="drawdown">'
        f'<div class="card-head"><h2>Drawdown{sup_all}</h2></div>'
        '<div class="chart-wrap"><div id="drawdown-chart" class="chart"></div>'
        '<div id="drawdown-tooltip" class="tooltip" hidden></div></div>'
        "</section>\n"
        '<section class="card" id="scatter">'
        f'<div class="card-head"><h2>Risk / return{sup_all}</h2>'
        '<div class="section-tools">'
        '<button type="button" class="seg-btn scatter-x-btn active" data-x="mdd" '
        'aria-pressed="true">MaxDD</button>'
        '<button type="button" class="seg-btn scatter-x-btn" data-x="vol" '
        'aria-pressed="false">Vol</button>'
        "</div></div>"
        '<div id="scatter-chart" class="chart"></div>'
        "</section>\n"
        '<section class="card" id="heatmap">'
        f'<div class="card-head"><h2>Year{sup_all}</h2></div>'
        f"{_heatmap_html(series_list)}"
        "</section>\n"
        '<section class="card" id="leaderboard">'
        f'<div class="card-head"><h2>Leaderboard{sup_all}</h2></div>'
        f"{_leaderboard_html(series_list)}"
        "</section>\n"
        f"{costs_section}\n"
        '<footer class="footnotes" id="footnotes">'
        f"{_skipped_html(cleaned)}"
        f"<ol>{sources}</ol>"
        "</footer>\n"
        "</main>\n"
        f'<script type="application/json" id="bt-data">{payload}</script>\n'
        f"<script>\n{js}\n</script>\n"
        "</body>\n</html>\n"
    )
