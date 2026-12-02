# Ideas (agy)

Context reviewed: `.coop/vn-lessons/00-brief.md`, `.lavish/2026-11-27-vietnam-agent-alpha.html` (1,254 lines), `vnalpha-vn-catalysts.md`, `vnalpha-vn-micro.md`, and `vnalpha-vn-stack.md`. None of the three new research lane files (`vnlessons-houses.md`, `vnlessons-brokers.md`, `vnlessons-credit.md`) exist yet, so every visual below is designed around data shapes those lanes can verify without requiring interpolated or synthetic series.

### Design baseline inherited from the companion page
- Reuse the exact light/dark token palette (`--bg`, `--surface`, `--surface-2`, `--accent: #0f7a6c / #3cc2ae`, `--ok`, `--warn`, `--bad`), `16px` mobile gutter, Chart.js 4.4.7, card-stacking tables (`@media (max-width: 720px)`), and 2-column numbered footnote index from `.lavish/2026-11-27-vietnam-agent-alpha.html:12-272` and `:1015-1054`.
- Link back to the companion page rather than repeating Catalyst Bench IR scores, the 112-ticker liquidity funnel, the 12-catalyst table, or the 6 VAS/PIT pitfalls (`.lavish/2026-11-27-vietnam-agent-alpha.html:333-1013`).
- Tie every new **Agent Rule** directly into the companion page's 4-layer architecture (`T0 Deterministic Guardrail`, `T2 Thematic Sorter`, `T2 Deep Analyst`, `T3 PM / Risk Overlay`, `.lavish/2026-11-27-vietnam-agent-alpha.html:824-882` and `vnalpha-vn-stack.md:135-143`) so the two pages read as one system.

---

## Approach 1: "Regime Playbook" — 3-Act Linear Arc + Consolidated Agent Rulebook

**Structure (4 main sections + Sources):**
1. **Hero & Bridge** — 4 stat tiles summarizing the market-memory thesis (e.g., worst drawdown / recovery length, current retail/margin or bond-wall load, FTSE 4-tranche horizon, house consensus EPS/growth band) + a 1-line link back to the Catalyst Bench page.
2. **Section 1 · Lessons (Market Memory: 2006–2025)** — Focuses on 4–5 recurring Vietnam regime shocks (credit/bubble bust 2007–2009, inflation & bank NPL cycle 2011–2012, retail/margin boom-bust & 2022–2023 corporate bond / SCB liquidity freeze, and the Apr 2025 tariff shock & rebound from `vnalpha-vn-catalysts.md:181`).
   - *Hero visual*: **Discrete Episode Impact Bar Chart** (Chart.js horizontal grouped bar: peak-to-trough drawdown % and recovery window or bond-stress metric per dated episode) paired with a lightweight **inline SVG regime rail** showing the recurring trigger pattern (credit/margin surge → policy/liquidity snap → forced selling → quality rebound). Using discrete episode bars instead of a continuous 20-year line avoids fabricating monthly points if `vnlessons-credit.md` supplies verified episode anchors.
   - *Lesson-to-Rule pairing*: 4–5 compact cards below the chart; each card has `What happened (cited)` → `Why naive agents get hurt` → **`Agent Rule` badge** (`IF <observable trigger> THEN <T0/T2/T3 action>`).
3. **Section 2 · Insights (What Drives Vietnam Now, Late 2026)** — Focuses on the live structural forces shaping returns today: domestic retail + record 457.5T VND margin overhang (`vnalpha-vn-micro.md:28`) vs. persistent foreign selling (`vnalpha-vn-micro.md:33`), bank credit-growth targets vs. real-estate bond maturity walls (`vnalpha-vn-catalysts.md:106,196`), earnings concentration vs. valuation bands, and where VinaCapital / Dragon Capital / Dynam vs. local brokers (SSI, Vietcap, HSC, VNDirect, etc.) agree or diverge.
   - *Hero visuals (2-up grid, stacks on phone)*:
     - Left: **Chart.js Diverging / Grouped Bar Chart** of current flow & credit tensions (e.g., verified foreign net flow vs. domestic liquidity / margin debt, or bank credit growth vs. real-estate bond maturities from `vnlessons-credit.md` and `vnlessons-brokers.md`).
     - Right: **Institutional View Matrix** (compact HTML grid/cards showing each named house/broker's dated stance on 4 themes: Banks/Credit, Real Estate, Consumer/Exports, Valuation — with explicit `Agree` / `Split` chips).
   - *Insight-to-Rule pairing*: Each structural driver ends with a 1-line `Agent Rule` (e.g., neutralizing retail turnover drag per `vnalpha-vn-micro.md:156`, gating real-estate longs on project permits + bond-refinancing clearance rather than sector beta).
4. **Section 3 · Foresights (2026–2028 Outlook & House Forecasts)** — Focuses on dated, attributed institutional forecasts and structural catalysts: FTSE Secondary Emerging 4-tranche flow schedule (Sep 2026 → Sep 2027, `vnalpha-vn-micro.md:43`), HNX→HOSE migration (28 Dec 2026, `vnalpha-vn-micro.md:48`), CCP target (Q1 2027, `vnalpha-vn-micro.md:42`), SBV credit-quota reform, MSCI watch items (FOL/foreign room), and 2026–2028 EPS/GDP/VN-Index targets.
   - *Hero visuals*:
     - **Attributed Forecast Range / Dot Plot** (Chart.js horizontal floating-bar or scatter plot showing each house/broker's named, dated 2026–2027 forecast band — e.g., EPS growth % or index target — so dispersion is visible at a glance and every point is attributed as a forecast, never blended into false precision).
     - **2026–2028 Catalyst Swimlane** (responsive CSS grid of dated milestones with status chips: `LIVE` / `SCHEDULED` / `TARGET` / `WATCH`, extending `.lavish/2026-11-27-vietnam-agent-alpha.html:394-425`).
   - *Foresight-to-Rule pairing*: `Trigger → Portfolio / Architecture Shift` cards (e.g., how the agent updates its FTSE flow model per tranche, what changes if CCP slips past Q1 2027 per `vnalpha-vn-micro.md:212`, and when shorting/T+0 actually unlocks vs. staying long-only).
5. **Section 4 · Consolidated Agent Rulebook** — Interactive filter bar (`All` / `T0 Risk & PIT` / `T2 Sorter` / `T2 Deep Analyst` / `T3 PM & Hedge`) over a responsive table (stacks to cards `<720px`) listing every rule from Sections 1–3 with its trigger signal, source lesson/insight/foresight, and data feed.

- **How it works:** Python builder (`build_lessons_artifact.py` mirroring `_vnalpha/build_artifact.py`) injects verified JSON data and agy-edited prose into one self-contained HTML file with Chart.js + inline SVG + vanilla JS filter for the Rulebook.
- **Cost:** Medium. 3–4 Chart.js charts, 1 small SVG rail, 1 filterable table. Reuses 90% of the old page's CSS and responsive patterns, keeping mobile QA straightforward.
- **Main risk:** Scope creep into prose-heavy cards if each Lesson/Insight/Foresight card turns into a mini-essay, or visual sparsity if one research lane returns fewer comparable numeric forecasts than expected (mitigated by capping card copy at 2–3 tight lines and using a dot/bar chart that renders cleanly with 4–8 attributed houses).

---

## Approach 2: "Regime Switchboard" — Interactive Agent-First Control Panel

**Structure:**
- Opens with an **Interactive Market Regime Switchboard** (4 selectable regime buttons: *Credit & Retail Euphoria*, *Bond / Margin Stress*, *External / Tariff Shock*, *Institutional / FTSE Re-rating*). Clicking a regime highlights the active **Agent Rules** and dynamically filters matching historical Lessons, current Insights, and 2026–2028 Foresights.
- Below the switchboard, three linear sections (**Lessons**, **Insights**, **Foresights**) still render in full so nothing is hidden on mobile or print, with regime tags linking them back to the top switchboard.
- **Visuals:**
  - *Hero*: Interactive regime state-machine SVG + active-rule readout tiles.
  - *Lessons*: Chart.js **Scatter / Bubble Plot** (x = drawdown depth %, y = recovery months, bubble = margin/bond stress indicator) across historical episodes.
  - *Insights*: Chart.js **Stacked Bar** comparing market-driver weights (foreign vs. retail flows, sector profit shares).
  - *Foresights*: **Bull / Base / Bear Scenario Matrix** attributed by house/broker with dated trigger thresholds.
- **How it works:** Vanilla JS state binds the top switchboard to CSS highlight/filter classes across the three sections and updates a Chart.js highlight dataset.
- **Cost:** Medium-High. Higher JS/CSS complexity, more interactive states to verify, and a bubble/scatter chart requires exact verified x/y pairs for every episode (harder to populate cleanly if one episode lacks an exact recovery-month figure).
- **Main risk:** Violating the "fewer words, fast visual scan" feel on mobile: interactive switchboards can add vertical chrome before the first data visual, and `shot.py` static screenshots only capture the default tab state unless scripted.

---

## Approach 3: "3-Panel Executive Brief" — Ultra-Compact Visual-First Page

**Structure:**
- Strictly 3 sections (**1. Lessons**, **2. Insights**, **3. Foresights**) + Sources, with **no separate Section 4 Rulebook**. Designed to be read end-to-end on a phone in under 3 minutes.
- Every section follows one rigid visual template: **1 Hero Chart** → **3–4 two-column paired strips** (`Market Evidence` on left | `Agent Rule` on right, stacking vertically on phone).
- **Visuals:**
  - *Lessons*: Chart.js **Horizontal Drawdown Bar Chart** (4–5 landmark episodes, peak-to-trough % + date labels).
  - *Insights*: **4-Tile Market Pulse Strip** + 1 Chart.js **Grouped Bar** (current credit/bond/flow tension or valuation vs. historical average).
  - *Foresights*: Chart.js **Horizontal Range / Dot Plot** of attributed 2026–2028 house/broker forecasts + compact dated catalyst checklist.
- **How it works:** Pure static HTML/CSS + 3 Chart.js charts (zero custom interactive state beyond Chart.js tooltips and anchor nav pills).
- **Cost:** Low. Fastest to build, minimal JS surface, easiest to keep 100% overflow-free on phone widths and fastest to fact-check.
- **Main risk:** Over-compression. Without a consolidated Agent Rulebook or an Institutional Consensus/Divergence view, a VC investor comparing VinaCapital vs. Dragon Capital vs. SSI/Vietcap cannot quickly scan "what do all the agent rules add up to?" or "where do the top local houses actually disagree?"

---

## Recommendation

**Recommend Approach 1 ("Regime Playbook")**, borrowing Approach 3's discipline on copy length (short captions, zero essay paragraphs) and discrete-episode charting.

**Why Approach 1 wins for this brief:**
1. **Matches the brief's exact structure and checks:** Delivers three unmistakable, linear, visual-first sections (`Lessons`, `Insights`, `Foresights`), each leading with a chart/visual and binding every finding to an explicit `Agent Rule` (`00-brief.md:26`), with zero content hidden behind tabs.
2. **Turns institutional research into an actionable spec:** The short Section 4 **Consolidated Agent Rulebook** (filterable by `T0 / T2-Sorter / T2-Analyst / T3-PM`) is the bridge a VC/quant reader actually needs — it converts historical memory and 2026–2028 house views directly into the architecture already defined in `.lavish/2026-11-27-vietnam-agent-alpha.html:824-882`.
3. **Honest with uncertain or heterogeneous research data:** Discrete episode bars (Lessons), a Consensus-vs-Divergence grid (Insights), and a named, dated Forecast Range/Dot plot (Foresights) all degrade gracefully regardless of whether the three necro lanes return 4 episodes or 6, or 5 broker targets or 10 — and they make forecast attribution ("Dragon Capital expects...", "SSI projects...") visually impossible to confuse with historical fact (`00-brief.md:18`).
4. **Low mobile & verification risk:** Reuses the proven CSS tokens, Chart.js 4.4.7 setup, card-stacking table media query, and footnote anchor pattern from `.lavish/2026-11-27-vietnam-agent-alpha.html`, making `shot.py` phone checks and ≥15-claim source audits predictable.
