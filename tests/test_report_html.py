"""vnq.report.html.render: self-contained visual backtest page (btviz lane)."""

import json
import math
import re
from pathlib import Path

from vnq.report.html import render

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "tests" / "golden" / "report" / "sample.json"


def _load_sample() -> dict:
    return json.loads(SAMPLE.read_text(encoding="utf-8"))


def _pct(value: float | None) -> str:
    if value is None:
        return "—"
    return f"{value * 100:+.1f}%"


def _embedded(html_text: str) -> dict:
    match = re.search(
        r'<script type="application/json" id="bt-data">(.*?)</script>',
        html_text,
        re.DOTALL,
    )
    assert match is not None, "embedded JSON data block missing"
    return json.loads(match.group(1).replace("<\\/", "</"))


def _body_without_data(html_text: str) -> str:
    return re.sub(r'<script type="application/json".*?</script>', "", html_text, flags=re.DOTALL)


def test_sample_fixture_shape() -> None:
    data = _load_sample()
    assert len(data["series"]) >= 8
    kinds = [s["kind"] for s in data["series"]]
    assert kinds.count("strategy") == 2
    assert {"etf", "index", "fund", "blend"}.issubset(set(kinds))
    years = {d[:4] for d in data["dates"]}
    assert years == {str(y) for y in range(2016, 2025)}
    assert all(d < "2025-01-01" for d in data["dates"])
    assert data["meta"]["end"] <= "2024-12-31"
    assert all(len(s["nav"]) == len(data["dates"]) for s in data["series"])
    assert all(len(s["dd"]) == len(data["dates"]) for s in data["series"])
    # at least one series starts late (leading nulls before a later first_date)
    late = [
        s
        for s in data["series"]
        if s["nav"][0] is None and (s["metrics"].get("first_date") or "") > "2018-01-01"
    ]
    assert late, "no late-starting series in fixture"
    assert {c["cost"] for c in data["costs"]} == {"ssi", "tcbs", "retail"}
    assert data["gate"] and data["skipped"]
    assert all(math.isfinite(v) for s in data["series"] for v in s["nav"] if v is not None)


def test_render_full_document_and_meta() -> None:
    html_text = render(_load_sample())
    assert html_text.startswith("<!DOCTYPE html>")
    assert "<title>" in html_text
    assert 'name="viewport"' in html_text
    match = re.search(r'<meta name="claude:search" content="([^"]+)">', html_text)
    assert match is not None
    content = match.group(1)
    sentences = [s for s in re.split(r"\.\s+", content.strip().rstrip(".")) if s]
    assert len(sentences) == 2, content
    # claude:search immediately follows </title>
    assert "</title>\n" + match.group(0) in html_text or "</title>" + match.group(0) in html_text


def test_subtitle_dates_come_from_meta() -> None:
    html_text = render(_load_sample())
    assert "Backtest 2016-2024, net of costs" in html_text
    data = _load_sample()
    data["meta"] = {**data["meta"], "start": "2017-03-01", "end": "2023-11-30"}
    assert "Backtest 2017-2023, net of costs" in render(data)


def test_no_external_assets_and_embedded_json_escaped() -> None:
    html_text = render(_load_sample())
    assert "<script src" not in html_text
    assert "<link" not in html_text.lower()
    assert "<img" not in html_text.lower()
    assert "@import" not in html_text
    assert "fonts.googleapis" not in html_text
    data = _embedded(html_text)
    assert data["meta"]["cost"] == "ssi"
    assert "<" not in re.search(r'id="bt-data">(.*?)</script>', html_text, re.DOTALL).group(1).replace(
        "<\\/", ""
    )


def test_embedded_json_neutralises_script_breakout() -> None:
    data = _load_sample()
    data["series"][0]["label"] = "evil </script><script>alert(1)</script>"
    html_text = render(data)
    assert "</script><script>alert(1)" not in html_text
    assert _embedded(html_text)["series"][0]["label"] == "evil </script><script>alert(1)</script>"
    assert data["series"][0]["label"] in html_text or "evil" in html_text


def test_tiles_best_strategy_etf_fund_index() -> None:
    data = _load_sample()
    html_text = render(data)
    tiles = html_text.split('id="tiles"', 1)[1].split('id="gate"', 1)[0]
    strategies = [s for s in data["series"] if s["kind"] == "strategy"]
    best_strategy = max(strategies, key=lambda s: s["metrics"]["cagr"])
    assert "Best strategy" in tiles
    assert _pct(best_strategy["metrics"]["cagr"]) in tiles
    etf = next(s for s in data["series"] if s["kind"] == "etf")
    assert "E1VFVN30" in tiles and _pct(etf["metrics"]["cagr"]) in tiles
    funds = [s for s in data["series"] if s["kind"] == "fund"]
    best_fund = max(funds, key=lambda s: s["metrics"]["cagr"])
    assert "Best fund" in tiles and _pct(best_fund["metrics"]["cagr"]) in tiles
    index = next(s for s in data["series"] if s["kind"] == "index")
    assert "VNINDEX" in tiles and _pct(index["metrics"]["cagr"]) in tiles


def test_gate_badges_pass_fail_with_counts() -> None:
    html_text = render(_load_sample())
    assert "FAIL 6/9" in html_text
    assert "PASS 9/9" in html_text
    assert 'class="gate-badge gate-fail"' in html_text
    assert 'class="gate-badge gate-pass"' in html_text
    assert ".gate-fail" in html_text and ".gate-pass" in html_text


def test_theme_variables_light_and_dark() -> None:
    html_text = render(_load_sample())
    assert "prefers-color-scheme: dark" in html_text
    assert ':root[data-theme="dark"]' in html_text
    assert ':root[data-theme="light"]' in html_text
    assert "--bg:" in html_text and "--surface:" in html_text and "--text:" in html_text


def test_colour_blind_safe_palette_present() -> None:
    html_text = render(_load_sample())
    # Okabe-Ito core colours
    assert "#0072B2" in html_text
    assert "#D55E00" in html_text
    assert "#009E73" in html_text


def test_charts_log_chips_crosshair_and_resize_redraw() -> None:
    html_text = render(_load_sample())
    for needle in (
        'id="growth-chart"',
        'id="drawdown-chart"',
        'id="scatter-chart"',
        'id="log-toggle"',
        ">Log<",
        "crosshair",
        "tooltip",
        "chip",
        "addEventListener('resize'",
        "clientWidth",
        "createElementNS",
    ):
        assert needle in html_text, needle
    # chart text sized in px at container width, never below 11px
    assert re.search(r"font-size:\s*11px", html_text)
    assert "preserveAspectRatio" not in html_text or "0 0 ${w}" in html_text or '0 0 " + w' in html_text


def test_no_wide_viewbox_scaling() -> None:
    html_text = render(_load_sample())
    # viewBox must be built from the live container width, not a fixed wide box
    assert '"0 0 960' not in html_text and "'0 0 960" not in html_text
    assert "viewBox" in html_text


def test_heatmap_leaderboard_and_costs_sections() -> None:
    data = _load_sample()
    html_text = render(data)
    assert 'id="heatmap"' in html_text
    assert 'id="leaderboard"' in html_text
    assert 'id="costs"' in html_text
    for year in ("2016", "2022", "2024"):
        assert year in html_text
    # sortable leaderboard headers
    for key in ("cagr", "sharpe", "mdd"):
        assert f'data-sort="{key}"' in html_text
    # cost sensitivity mentions every broker cost
    for cost in ("ssi", "tcbs", "retail"):
        assert cost in html_text
    # every series label appears (leaderboard / heatmap)
    for series in data["series"]:
        assert series["label"] in html_text


def test_footnotes_sources_and_skipped() -> None:
    html_text = render(_load_sample())
    for url in (
        "https://fmarket.vn",
        "https://finance.vietstock.vn",
        "https://dchart-api.vndirect.com.vn",
        "https://cafef.vn",
    ):
        assert f'href="{url}"' in html_text, url
    assert 'id="footnotes"' in html_text
    assert "c3_quality_value" in html_text
    assert "no fundamentals data" in html_text
    # footnote numbers marked on charts/sections
    assert "<sup" in html_text


def test_horizontal_scroll_contained_in_boxes() -> None:
    html_text = render(_load_sample())
    assert "box-sizing: border-box" in html_text
    assert "overflow-x: auto" in html_text
    assert 'class="scroll-x"' in html_text


def test_handles_empty_and_missing_kinds() -> None:
    empty = {
        "meta": {"start": "2016-01-01", "end": "2024-12-31", "cost": "ssi"},
        "dates": [],
        "series": [],
        "costs": [],
        "gate": [],
        "skipped": [],
    }
    html_text = render(empty)
    assert "Backtest 2016-2024, net of costs" in html_text
    assert "—" in html_text
    assert id(empty)  # silence linters about reuse
    only_strategy = {
        "meta": {"start": "2016-01-01", "end": "2024-12-31", "cost": "ssi"},
        "dates": ["2016-01-08"],
        "series": [
            {
                "id": "s1",
                "label": "Only strat",
                "kind": "strategy",
                "nav": [1.0],
                "dd": [0.0],
                "metrics": {"cagr": 0.1, "vol": 0.2, "sharpe": 0.5, "mdd": -0.1},
                "annual": {},
            }
        ],
        "costs": [],
        "gate": [],
        "skipped": [],
    }
    out = render(only_strategy)
    assert "Only strat" in out
    assert _embedded(out)["series"][0]["id"] == "s1"


def test_handles_null_metrics_and_nonfinite_values() -> None:
    data = {
        "meta": {"start": "2016-01-01", "end": "2024-12-31"},
        "dates": ["2016-01-08", "2016-01-15"],
        "series": [
            {
                "id": "s1",
                "label": "Nulls",
                "kind": "strategy",
                "nav": [None, 1.01],
                "dd": [None, -0.01],
                "metrics": {"cagr": None, "vol": float("nan"), "sharpe": None, "mdd": None},
                "annual": {"2016": None},
            }
        ],
        "costs": [{"strategy": "s1", "cost": "ssi", "cagr": None}],
        "gate": [{"strategy": "s1", "passed": False, "criteria_passed": 3, "criteria_total": 9}],
        "skipped": [],
    }
    html_text = render(data)
    body = _body_without_data(html_text)
    assert "NaN" not in body and "nan" not in body.lower().replace("finance", "")
    assert "FAIL 3/9" in html_text
    embedded = _embedded(html_text)
    assert embedded["series"][0]["metrics"]["vol"] is None
    assert "null" in re.search(r'id="bt-data">(.*?)</script>', html_text, re.DOTALL).group(1)


def test_render_is_pure_and_does_not_mutate_input() -> None:
    data = _load_sample()
    snapshot = json.dumps(data, sort_keys=True)
    first = render(data)
    second = render(data)
    assert first == second
    assert json.dumps(data, sort_keys=True) == snapshot


def test_handles_missing_series_keys_and_unknown_cost_strategy() -> None:
    data = {
        "dates": ["2020-01-03"],
        "series": [{"id": "x", "label": "X <b>&\"q\"", "kind": "weird"}],
        "costs": [{"strategy": "ghost", "cost": "ssi", "cagr": 0.05}],
        "gate": [{"strategy": "ghost"}],
        "skipped": [{"id": "y"}],
    }
    html_text = render(data)
    assert "X &lt;b&gt;&amp;&quot;q&quot;" in html_text
    assert "ghost" in html_text
    assert _embedded(html_text)["series"][0]["kind"] == "weird"


def test_missing_meta_dates_fall_back_to_data_dates() -> None:
    data = _load_sample()
    data["meta"] = {}
    html_text = render(data)
    assert "Backtest 2016-2024, net of costs" in html_text


def test_store_label_and_superseded_banner() -> None:
    clean = _load_sample()
    clean["meta"] = {**clean["meta"], "store": "data/honest", "clean_data": True}
    clean_html = render(clean)
    assert "Store: data/honest" in clean_html
    assert 'id="superseded-banner"' not in clean_html
    assert "Old report (superseded)" not in clean_html

    legacy = _load_sample()
    legacy["meta"] = {k: v for k, v in legacy["meta"].items() if k not in ("store", "clean_data")}
    legacy_html = render(legacy)
    assert "Store: unknown" in legacy_html
    assert 'id="superseded-banner"' in legacy_html
    assert "Old report (superseded)" in legacy_html

    non_clean = _load_sample()
    non_clean["meta"] = {**non_clean["meta"], "store": "data", "clean_data": False}
    non_clean_html = render(non_clean)
    assert "Store: data" in non_clean_html
    assert 'id="superseded-banner"' in non_clean_html
    assert "Old report (superseded)" in non_clean_html
