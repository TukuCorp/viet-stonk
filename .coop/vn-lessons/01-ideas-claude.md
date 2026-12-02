# Ideas (claude)

## A. Three-act page: Memory → Now → Next (recommended)
- **Lessons (Memory):** one master chart — VN-Index 2006-2026 log line with shaded drawdown bands (2007-09, 2011-12, 2018, 2020, 2022, 2025) and annotated triggers (credit boom, SBV tightening, bond-market freeze, tariff shock). Below it, a "lesson card" grid: each card = one-line lesson + tiny stat + **Agent rule** chip (e.g. "Margin/market-cap > X% → cut gross exposure"). Drawdown table → horizontal bar (depth %) + months-to-recover dots.
- **Insights (Now):** stat tiles (credit growth, margin debt, foreign net flows, P/E vs history), a "who's right" broker scoreboard (forecast VN-Index target vs actual, dot plot by year) → lesson: consensus targets are anchors, not signals. A bond/bank stress strip (late payments, NPL).
- **Foresights (Next):** house-view matrix (VinaCapital / Dragon / Dynam / brokers × GDP, EPS growth, target, top sectors) as a heat-table; scenario fan (bear/base/bull) from cited targets; a "watch-list" of falsifiers (what would prove each foresight wrong) mapped to data feeds an agent monitors.
- Close with "What changes in the agent design" — a diff vs the old page's architecture (new guardrail nodes in SVG).
- Cost: moderate; reuses old page tokens/Chart.js. Risk: research lanes may not deliver long series → master chart thin; fallback to year-end closes only.

## B. Episode-by-episode timeline
Vertical timeline, one panel per crisis with mini chart + house quotes + agent rule. Rich but wordy, repeats per episode; weaker on foresights. Reject as primary; borrow the per-episode "agent rule" chip.

## C. Agent-rulebook first
Page organised by agent rules (risk, sizing, catalyst calendar, credit gating), each backed by history and outlook. Most actionable, but loses the lessons/insights/foresights framing the user asked for. Use as the final summary table only.

## Shared choices
- EN only (no VI asked). Footnoted sources, labels kept; forecasts attributed with date.
- Charts: Chart.js 4.4.7 (same as old page), inline SVG for timeline/architecture.
- Prose ≤ 2 lines per caption; agy writes captions/cards from a fact-first draft.
