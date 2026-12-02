from pathlib import Path

out_dir = Path(r"C:/Users/tukum/Downloads/viet-stonk/.lavish")
out_dir.mkdir(parents=True, exist_ok=True)
out_file = out_dir / "2026-11-27-vietnam-agent-alpha.html"

html = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Agentic Fundamental Alpha in Vietnam | Catalyst Bench Adaptation</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/daisyui@5.5.19/daisyui.css" />
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/daisyui@5.5.19/themes.css" />
  <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4.2.4/dist/index.global.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.7/dist/chart.umd.min.js"></script>
  <style>
    :root {
      --bg: #f6f8f7;
      --surface: #ffffff;
      --surface-2: #edf2f0;
      --border: #d5dfdc;
      --text: #13201d;
      --muted: #4b5d58;
      --accent: #0f7a6c;
      --accent-soft: #e0f2ef;
      --ok: #2f855a;
      --ok-bg: #e6f4ec;
      --warn: #b7791f;
      --warn-bg: #fdf3e1;
      --bad: #c2410c;
      --bad-bg: #fceae3;
      --chart-grid: rgba(19, 32, 29, 0.08);
      --chart-text: #4b5d58;
    }
    @media (prefers-color-scheme: dark) {
      :root {
        --bg: #0f1514;
        --surface: #161f1d;
        --surface-2: #1e2a27;
        --border: #2c3c38;
        --text: #ebf2f0;
        --muted: #9eb0aa;
        --accent: #3cc2ae;
        --accent-soft: rgba(60, 194, 174, 0.14);
        --ok: #6fcf97;
        --ok-bg: rgba(111, 207, 151, 0.15);
        --warn: #e6b75a;
        --warn-bg: rgba(230, 183, 90, 0.15);
        --bad: #f08a5d;
        --bad-bg: rgba(240, 138, 93, 0.16);
        --chart-grid: rgba(235, 242, 240, 0.09);
        --chart-text: #9eb0aa;
      }
    }
    *, *::before, *::after { box-sizing: border-box; }
    html, body {
      margin: 0;
      padding: 0;
      background: var(--bg);
      color: var(--text);
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      line-height: 1.5;
      overflow-x: hidden;
    }
    .page-wrap {
      max-width: 1180px;
      margin: 0 auto;
      padding: 20px 16px 56px;
    }
    .panel {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 18px;
    }
    .panel-soft {
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 14px;
    }
    .chip {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      padding: 3px 9px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 700;
      letter-spacing: 0.01em;
      white-space: nowrap;
    }
    .chip-ok { color: var(--ok); background: var(--ok-bg); }
    .chip-warn { color: var(--warn); background: var(--warn-bg); }
    .chip-bad { color: var(--bad); background: var(--bad-bg); }
    .chip-accent { color: var(--accent); background: var(--accent-soft); }
    .stat-num {
      display: inline-block;
      font-size: 28px;
      font-weight: 800;
      line-height: 1.1;
      padding: 4px 10px;
      border-radius: 10px;
      font-variant-numeric: tabular-nums;
    }
    .sec-kicker {
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--accent);
      margin-bottom: 4px;
    }
    h1, h2, h3 { margin: 0; color: var(--text); letter-spacing: -0.015em; }
    h1 { font-size: clamp(24px, 4vw, 36px); font-weight: 800; line-height: 1.15; }
    h2 { font-size: clamp(19px, 2.6vw, 24px); font-weight: 800; line-height: 1.25; }
    h3 { font-size: 15px; font-weight: 700; line-height: 1.3; }
    .muted { color: var(--muted); }
    .fn {
      font-size: 11px;
      font-weight: 700;
      color: var(--accent);
      text-decoration: none;
      vertical-align: super;
      margin-left: 1px;
    }
    .fn:hover { text-decoration: underline; }
    .nav-pills {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-top: 14px;
    }
    .nav-pill {
      padding: 6px 12px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text);
      font-size: 13px;
      font-weight: 600;
      text-decoration: none;
    }
    .nav-pill:hover { border-color: var(--accent); color: var(--accent); }
    .filter-btn {
      padding: 7px 13px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text);
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
    }
    .filter-btn.active {
      background: var(--accent);
      border-color: var(--accent);
      color: #ffffff;
    }
    .table-wrap {
      width: 100%;
      overflow-x: auto;
      -webkit-overflow-scrolling: touch;
      border: 1px solid var(--border);
      border-radius: 12px;
      background: var(--surface);
    }
    table.data-table {
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
      min-width: 680px;
    }
    table.data-table th {
      text-align: left;
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--muted);
      background: var(--surface-2);
      padding: 10px 12px;
      border-bottom: 1px solid var(--border);
    }
    table.data-table td {
      padding: 10px 12px;
      border-bottom: 1px solid var(--border);
      vertical-align: top;
      color: var(--text);
    }
    table.data-table tr:last-child td { border-bottom: none; }
    @media (max-width: 720px) {
      .table-wrap { overflow-x: visible; border: none; background: transparent; }
      table.data-table, table.data-table tbody, table.data-table tr, table.data-table td {
        display: block;
        width: 100%;
        min-width: 0 !important;
      }
      table.data-table thead { display: none; }
      table.data-table tr {
        background: var(--surface-2);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 10px 12px;
        margin-bottom: 10px;
      }
      table.data-table td {
        padding: 4px 0;
        border-bottom: none;
        overflow-wrap: anywhere;
      }
    }
    .chart-box {
      position: relative;
      width: 100%;
      height: 300px;
    }
    .chart-box-tall {
      position: relative;
      width: 100%;
      height: 410px;
    }
    .chart-box-sm {
      position: relative;
      width: 100%;
      height: 250px;
    }
    .milestone-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(145px, 1fr));
      gap: 10px;
    }
    .milestone {
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px 12px;
    }
    .arch-svg {
      width: 100%;
      height: auto;
      display: block;
    }
    .source-list {
      columns: 1;
      column-gap: 24px;
      padding-left: 18px;
      margin: 0;
      font-size: 12px;
      color: var(--muted);
    }
    @media (min-width: 820px) {
      .source-list { columns: 2; }
    }
    .source-list li {
      break-inside: avoid;
      margin-bottom: 6px;
      overflow-wrap: anywhere;
    }
    .source-list a { color: var(--accent); text-decoration: none; }
    .source-list a:hover { text-decoration: underline; }
    .score-bar-track {
      width: 72px;
      height: 8px;
      border-radius: 999px;
      background: var(--surface-2);
      overflow: hidden;
      display: inline-block;
      vertical-align: middle;
      margin-right: 6px;
    }
    .score-bar-fill {
      height: 100%;
      border-radius: 999px;
      background: var(--accent);
    }
  </style>
</head>
<body>
<main class="page-wrap">

  <!-- HERO & EXECUTIVE VERDICT -->
  <header class="panel" style="margin-bottom: 20px;">
    <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:flex-start; gap:12px;">
      <div style="max-width: 760px;">
        <div class="sec-kicker">Catalyst Bench v0.5 Applied to Vietnam Equities</div>
        <h1>Where AI Agents Can Find Fundamental Alpha in Vietnam</h1>
        <p class="muted" style="margin: 8px 0 0; font-size: 14px;">
          Grounded in Fundamental Research Labs' Catalyst Bench v0.5 (Nov 2026)<a class="fn" href="#s1">[1]</a> and verified against late-2026 HOSE, HNX, and UPCoM rules, live 60-session liquidity data, and 15 local data feeds.
        </p>
      </div>
      <div style="display:flex; flex-wrap:wrap; gap:6px;">
        <span class="chip chip-accent">As of 27 Nov 2026</span>
        <span class="chip chip-ok">Primary Sources Verified</span>
      </div>
    </div>

    <!-- 4 STAT TILES -->
    <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap:12px; margin-top:18px;">
      <div class="panel-soft">
        <div style="font-size:12px; font-weight:600;" class="muted">Catalyst Bench Frontier IR</div>
        <div style="margin:8px 0 6px;"><span class="stat-num chip-ok">+1.53</span></div>
        <div style="font-size:12px;" class="muted">Sonnet 5.5 (70% stock-specific after 20 factors)<a class="fn" href="#s1">[1]</a></div>
      </div>
      <div class="panel-soft">
        <div style="font-size:12px; font-weight:600;" class="muted">Liquid VN Universe (&ge;20B VND)</div>
        <div style="margin:8px 0 6px;"><span class="stat-num chip-warn">112</span></div>
        <div style="font-size:12px;" class="muted">Tickers vs. 320 in US; top 50 = 76.1% turnover<a class="fn" href="#s12">[12]</a></div>
      </div>
      <div class="panel-soft">
        <div style="font-size:12px; font-weight:600;" class="muted">Single-Stock Shorting in VN</div>
        <div style="margin:8px 0 6px;"><span class="stat-num chip-bad">0%</span></div>
        <div style="font-size:12px;" class="muted">Not operational; VN30F1M is the sole liquid hedge<a class="fn" href="#s10">[10]</a></div>
      </div>
      <div class="panel-soft">
        <div style="font-size:12px; font-weight:600;" class="muted">Hybrid Agent Base Cost</div>
        <div style="margin:8px 0 6px;"><span class="stat-num chip-ok">$134/wk</span></div>
        <div style="font-size:12px;" class="muted">$1,742/quarter for 80 names; data beats token cost<a class="fn" href="#s25">[25]</a></div>
      </div>
    </div>

    <!-- VERDICT -->
    <div style="margin-top:16px; padding:12px 14px; border-left:4px solid var(--accent); background:var(--accent-soft); border-radius:0 10px 10px 0; font-size:14px;">
      <strong>Bottom line:</strong> Frontier AI agents can earn fundamental catalyst alpha in Vietnam because 70% to 80%+ retail turnover<a class="fn" href="#s13">[13]</a> and Vietnamese PDF-first filings create slower price discovery than US large caps. Copying the US Catalyst Bench design directly fails on three walls: no single-stock shorting, 112 liquid stocks instead of 320, and 30 to 60 bps one-way trading costs (5x US). The viable Vietnam build pairs a cheap single-agent thematic sorter with frontier deep analysts on 15 to 25 calendar-driven catalyst names, backed by an in-house point-in-time (PIT) VAS store and scored over 26 to 39 weeks against 4 equal-weight sector desks.
    </div>

    <nav class="nav-pills" aria-label="Section navigation">
      <a class="nav-pill" href="#foundation">1. Catalyst Bench Foundation</a>
      <a class="nav-pill" href="#microstructure">2. US vs. Vietnam Constraints</a>
      <a class="nav-pill" href="#catalysts">3. 12 Vietnam Catalysts</a>
      <a class="nav-pill" href="#cases">4. Case Studies &amp; Traps</a>
      <a class="nav-pill" href="#architecture">5. Data Stack &amp; Architecture</a>
      <a class="nav-pill" href="#sources">6. Sources</a>
    </nav>
  </header>

  <!-- SECTION 1: CATALYST BENCH FOUNDATION -->
  <section id="foundation" class="panel" style="margin-bottom: 20px;">
    <div class="sec-kicker">Section 1 &middot; The Empirical Foundation</div>
    <h2>What Catalyst Bench v0.5 Actually Proved</h2>
    <p class="muted" style="margin:6px 0 16px; font-size:14px;">
      320 US stocks (8 sectors &times; 40), weekly Monday trades over Q3 2026 (post-training cutoff), net of trading costs, controlled against 1,000,000 random portfolios, 7,131 technical rules, and 20 Barra/JKP factors.<a class="fn" href="#s1">[1]</a>
    </p>

    <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap:16px; align-items:start;">
      <div class="panel-soft">
        <h3 style="margin-bottom:8px;">Annualized Information Ratio: Raw vs. 20-Factor Adjusted</h3>
        <div class="chart-box">
          <canvas id="cbChart"></canvas>
        </div>
        <div style="font-size:12px; margin-top:8px;" class="muted">
          Dotted bar = 95th percentile of random portfolios (1.08 after 20 factors). Single-agent Codex thematic ablation ran 1x (raw IR 1.42; 20-factor adjusted not reported).<a class="fn" href="#s1">[1]</a>
        </div>
      </div>

      <div style="display:flex; flex-direction:column; gap:12px;">
        <div class="panel-soft">
          <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:6px;">
            <h3>Mode A: Multi-Agent Bottom-Up</h3>
            <span class="chip chip-ok">IR +1.53 / +1.39</span>
          </div>
          <p style="margin:0; font-size:13px;" class="muted">
            1 analyst per stock + 1 sector PM. Sonnet ran <strong>69 initial / 105 weekly searches per stock</strong> (19,559 total). Caught Karman's 29% lock-up expiry (-26% vs. sector), Lennox's impossible H2 EPS ramp (-21%), and Booz Allen's guilt-by-association selloff (+22%).<a class="fn" href="#s1">[1]</a>
          </p>
        </div>

        <div class="panel-soft">
          <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:6px;">
            <h3>Mode B: Single-Agent Thematic Sort</h3>
            <span class="chip chip-ok">IR +1.42 &middot; 15x Cheaper</span>
          </div>
          <p style="margin:0; font-size:13px;" class="muted">
            1 agent per sector ran <strong>1,248 searches total</strong> (vs. 19,559). Found one macro driver per sector (softening insurance rates, Strait of Hormuz reopening, regulated utilities) and sorted all 40 stocks cleanly.<a class="fn" href="#s1">[1]</a>
          </p>
        </div>

        <div class="panel-soft">
          <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:6px;">
            <h3>Why Weak Models Failed (GLM / Luna)</h3>
            <span class="chip chip-bad">IR +0.23 / +0.47 Adj.</span>
          </div>
          <p style="margin:0; font-size:13px;" class="muted">
            Half the search depth (39 to 47 requests/stock). GLM leaned on defensive/value factor tilts (dropped from 0.49 to 0.23 after factor control); Luna chased 1-month winners that reversed (-0.45 pp).<a class="fn" href="#s1">[1]</a>
          </p>
        </div>
      </div>
    </div>
  </section>

  <!-- SECTION 2: VIETNAM MICROSTRUCTURE & CONSTRAINTS -->
  <section id="microstructure" class="panel" style="margin-bottom: 20px;">
    <div class="sec-kicker">Section 2 &middot; Structural Reality Check</div>
    <h2>Where Vietnam Breaks the US Blueprint (Late 2026)</h2>
    <p class="muted" style="margin:6px 0 16px; font-size:14px;">
      Vietnam completed major plumbing upgrades in 2025 to 2026, yet remains a long-only, retail-dominated, bank-and-property-heavy market with 112 genuinely liquid tickers.<a class="fn" href="#s9">[9]</a><a class="fn" href="#s12">[12]</a>
    </p>

    <!-- 2026 MILESTONE STRIP -->
    <div class="milestone-grid" style="margin-bottom:18px;">
      <div class="milestone">
        <div style="font-size:11px; font-weight:700;" class="muted">Nov 2024</div>
        <div style="font-weight:700; font-size:13px; margin:2px 0 6px;">Circular 68 NPF</div>
        <span class="chip chip-ok">LIVE</span><a class="fn" href="#s8">[8]</a>
      </div>
      <div class="milestone">
        <div style="font-size:11px; font-weight:700;" class="muted">5 May 2025</div>
        <div style="font-weight:700; font-size:13px; margin:2px 0 6px;">KRX Core System</div>
        <span class="chip chip-ok">LIVE</span><a class="fn" href="#s7">[7]</a>
      </div>
      <div class="milestone">
        <div style="font-size:11px; font-weight:700;" class="muted">21 Sep 2026</div>
        <div style="font-weight:700; font-size:13px; margin:2px 0 6px;">FTSE EM (10% T1)</div>
        <span class="chip chip-ok">LIVE</span><a class="fn" href="#s9">[9]</a>
      </div>
      <div class="milestone">
        <div style="font-size:11px; font-weight:700;" class="muted">28 Dec 2026</div>
        <div style="font-weight:700; font-size:13px; margin:2px 0 6px;">HNX&rarr;HOSE Merge</div>
        <span class="chip chip-warn">SCHEDULED</span><a class="fn" href="#s11">[11]</a>
      </div>
      <div class="milestone">
        <div style="font-size:11px; font-weight:700;" class="muted">Q1 2027 Target</div>
        <div style="font-weight:700; font-size:13px; margin:2px 0 6px;">CCP Clearing</div>
        <span class="chip chip-warn">PENDING</span><a class="fn" href="#s14">[14]</a>
      </div>
      <div class="milestone">
        <div style="font-size:11px; font-weight:700;" class="muted">2026 Status</div>
        <div style="font-weight:700; font-size:13px; margin:2px 0 6px;">Shorting &amp; T+0</div>
        <span class="chip chip-bad">NOT LIVE</span><a class="fn" href="#s10">[10]</a>
      </div>
    </div>

    <!-- TWO CHARTS: SECTOR CONCENTRATION + LIQUIDITY FUNNEL -->
    <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap:16px; margin-bottom:18px;">
      <div class="panel-soft">
        <h3 style="margin-bottom:8px;">HOSE VNAllshare Free-Float Concentration (30 Sep 2026)<a class="fn" href="#s15">[15]</a></h3>
        <div class="chart-box-sm">
          <canvas id="sectorChart"></canvas>
        </div>
        <div style="font-size:12px; margin-top:6px;" class="muted">
          Financials (43.8%) + Real Estate (27.4%) = <strong>71.2%</strong> of free-float weight. Top 10 names = 52.6%.
        </div>
      </div>

      <div class="panel-soft">
        <h3 style="margin-bottom:8px;">Investable Liquidity Funnel (60-Session ADTV, Sep-Nov 2026)<a class="fn" href="#s12">[12]</a></h3>
        <div class="chart-box-sm">
          <canvas id="liqChart"></canvas>
        </div>
        <div style="font-size:12px; margin-top:6px;" class="muted">
          Market ADTV: 16,865B VND (~$657M). Top 50 tickers = 76.1% of turnover; top 100 = 90.5%.
        </div>
      </div>
    </div>

    <!-- 4-DESK VIETNAM BENCHMARK STRUCTURE -->
    <div style="margin-bottom:18px;">
      <h3 style="margin-bottom:10px;">Workable Vietnam Benchmark: 4 Desks &times; 25-30 Liquid Names (112 Total)</h3>
      <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap:10px;">
        <div class="panel-soft">
          <div style="display:flex; justify-content:space-between; align-items:center;">
            <strong>Desk 1: Financials</strong>
            <span class="chip chip-accent">30 names</span>
          </div>
          <div style="font-size:12px; margin-top:4px;" class="muted">Banks, brokers, insurance. 43.8% of index; deepest liquidity.</div>
        </div>
        <div class="panel-soft">
          <div style="display:flex; justify-content:space-between; align-items:center;">
            <strong>Desk 2: Real Estate</strong>
            <span class="chip chip-accent">25 names</span>
          </div>
          <div style="font-size:12px; margin-top:4px;" class="muted">Developers, industrial parks, construction. 27.4% of index.</div>
        </div>
        <div class="panel-soft">
          <div style="display:flex; justify-content:space-between; align-items:center;">
            <strong>Desk 3: Industrials &amp; Mat.</strong>
            <span class="chip chip-accent">30 names</span>
          </div>
          <div style="font-size:12px; margin-top:4px;" class="muted">Steel, chemicals, logistics, exports. Broad count, lower weight.</div>
        </div>
        <div class="panel-soft">
          <div style="display:flex; justify-content:space-between; align-items:center;">
            <strong>Desk 4: Consumer &amp; Tech</strong>
            <span class="chip chip-accent">27 names</span>
          </div>
          <div style="font-size:12px; margin-top:4px;" class="muted">Retail, F&amp;B, IT, power, pharma. Diversifies bank/property beta.</div>
        </div>
      </div>
    </div>

    <!-- US VS VIETNAM ADAPTATION TABLE -->
    <h3 style="margin-bottom:10px;">Catalyst Bench US vs. Vietnam Adaptation Matrix</h3>
    <div class="table-wrap">
      <table class="data-table">
        <thead>
          <tr>
            <th>Dimension</th>
            <th>Catalyst Bench US</th>
            <th>Vietnam Reality (Late 2026)</th>
            <th>Severity</th>
            <th>Required Agent Adaptation</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>Shorting</strong></td>
            <td>Up to 5% short/stock; 30 bps/yr borrow</td>
            <td>No single-stock short; no put warrants; only VN30F1M liquid (197k contracts/day)<a class="fn" href="#s10">[10]</a><a class="fn" href="#s16">[16]</a></td>
            <td><span class="chip chip-bad">5/5 Hard</span></td>
            <td>Long-only book; express negative catalysts via zero weight + VN30F1M beta hedge; score "avoided blowups" separately.</td>
          </tr>
          <tr>
            <td><strong>Universe Breadth</strong></td>
            <td>320 stocks (8 &times; 40); 13 weeks</td>
            <td>112 tickers &ge;20B VND ADTV; sampling error 1.7x higher in 1 quarter<a class="fn" href="#s12">[12]</a></td>
            <td><span class="chip chip-bad">5/5 Hard</span></td>
            <td>4 desks (112 names) evaluated over 26 to 39 weeks with bootstrap confidence intervals on IR.</td>
          </tr>
          <tr>
            <td><strong>Trading Cost</strong></td>
            <td>6 bps + impact (5 bp spread + 1 bp fee)</td>
            <td>30-60 bps one-way liquid (15-40 bp fee + 10 bp sell tax + spread)<a class="fn" href="#s17">[17]</a></td>
            <td><span class="chip chip-warn">4/5 High</span></td>
            <td>Cap weekly turnover at 20-40% (100% weekly turnover burns 16-31%/yr); trade only high-conviction catalysts.</td>
          </tr>
          <tr>
            <td><strong>Execution &amp; Bands</strong></td>
            <td>No daily band; clean close fill</td>
            <td>HOSE &plusmn;7% band; trần/sàn lockups; T+2 settlement; 457.5T VND margin overhang<a class="fn" href="#s18">[18]</a></td>
            <td><span class="chip chip-warn">4/5 High</span></td>
            <td>Cap orders at 10% ADTV; slice over 2-3 days; skip locked ceiling/floor names; monitor margin-call cascades.</td>
          </tr>
          <tr>
            <td><strong>Factor Model</strong></td>
            <td>20 Barra USE4 + JKP factors</td>
            <td>20 factors overfit; VN-4 (Market, Size, E/P, 12m Turnover) + 1m reversal dominates<a class="fn" href="#s19">[19]</a></td>
            <td><span class="chip chip-warn">4/5 High</span></td>
            <td>Regress returns on VN-4 + industry dummies; neutralize Size and high Turnover (retail speculation drag); use E/P, not P/B.</td>
          </tr>
          <tr>
            <td><strong>Filings &amp; PIT</strong></td>
            <td>EDGAR XBRL + Exa Snapshot</td>
            <td>Vietnamese scanned PDFs; vendors overwrite unaudited with audited figures<a class="fn" href="#s24">[24]</a></td>
            <td><span class="chip chip-warn">4/5 High</span></td>
            <td>Timestamp filings at dissemination; build immutable local PIT store with <code>knowledge_time</code> and dual OCR.</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>

  <!-- SECTION 3: 12 VIETNAM FUNDAMENTAL CATALYSTS -->
  <section id="catalysts" class="panel" style="margin-bottom: 20px;">
    <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:flex-end; gap:12px; margin-bottom:14px;">
      <div>
        <div class="sec-kicker">Section 3 &middot; Alpha Taxonomy</div>
        <h2>12 Vietnam Quarterly Catalysts Ranked for AI Agents</h2>
        <p class="muted" style="margin:4px 0 0; font-size:14px;">
          Scored out of 20 (Agent Edge, Signal Strength, Breadth, Public Data). Calendar-driven bottom-up catalysts (C1, C12, C2, C8) lead on statistical power and repeatability.
        </p>
      </div>
      <div style="display:flex; gap:6px; flex-wrap:wrap;" role="group" aria-label="Filter catalysts">
        <button class="filter-btn active" data-filter="all">All (12)</button>
        <button class="filter-btn" data-filter="bottom-up">Bottom-Up (6)</button>
        <button class="filter-btn" data-filter="thematic">Top-Down Sort (6)</button>
      </div>
    </div>

    <!-- STACKED RANKING CHART -->
    <div class="panel-soft" style="margin-bottom:16px;">
      <div class="chart-box-tall">
        <canvas id="catChart"></canvas>
      </div>
    </div>

    <!-- FILTERABLE CATALYST TABLE -->
    <div class="table-wrap">
      <table class="data-table" id="catTable">
        <thead>
          <tr>
            <th>Rank</th>
            <th>Catalyst Family</th>
            <th>Mode</th>
            <th>Horizon</th>
            <th>Agent Edge Mechanism</th>
            <th>2024-2026 Vietnam Evidence</th>
            <th>Label</th>
            <th>Score</th>
          </tr>
        </thead>
        <tbody>
          <tr data-mode="bottom-up">
            <td><strong>#1</strong></td>
            <td><strong>C1. Audit Reversal &amp; Filing Delay</strong></td>
            <td><span class="chip chip-accent">Bottom-Up</span></td>
            <td>2-8w</td>
            <td>Diff self-prepared vs. audited BCTC; parse auditor opinion (ngoại trừ / nhấn mạnh); track 90d &amp; +45d restriction clocks.<a class="fn" href="#s20">[20]</a></td>
            <td><strong>BGE</strong> FY24: +394B &rarr; -766B VND; HNX restricted May 2025 &amp; May 2026. <strong>LTG</strong>: 265B &rarr; 16.5B (-94%).<a class="fn" href="#s2">[2]</a></td>
            <td><span class="chip chip-ok">VERIFIED</span></td>
            <td><span class="score-bar-track"><span class="score-bar-fill" style="width:95%"></span></span><strong>19</strong></td>
          </tr>
          <tr data-mode="bottom-up">
            <td><strong>#2</strong></td>
            <td><strong>C12. AGM Guidance Arithmetic</strong></td>
            <td><span class="chip chip-accent">Bottom-Up</span></td>
            <td>2-10w</td>
            <td>Convert ĐHĐCĐ annual plans into required Q1/H1 run-rates; strip one-offs; flag impossible back-half ramps (Lennox analogue).</td>
            <td>FY25 plan hits/misses: <strong>FPT</strong> 97% PBT; <strong>VOS</strong> 81%; <strong>HAX</strong> only 22% of 260B PBT plan.<a class="fn" href="#s21">[21]</a></td>
            <td><span class="chip chip-ok">VERIFIED</span></td>
            <td><span class="score-bar-track"><span class="score-bar-fill" style="width:90%"></span></span><strong>18</strong></td>
          </tr>
          <tr data-mode="bottom-up">
            <td><strong>#3</strong></td>
            <td><strong>C2. Dilution &amp; Lock-Up Calendar</strong></td>
            <td><span class="chip chip-accent">Bottom-Up</span></td>
            <td>4-13w</td>
            <td>Track ESOP, stock dividends, private placements (1-yr pro / 3-yr strategic lock-ups under Law 56/2024); compute post-dilution EPS.<a class="fn" href="#s22">[22]</a></td>
            <td><strong>MSB</strong> paid 20% stock dividend in 2025 (31.2T VND capital) and queued another 20% for 2026.<a class="fn" href="#s22">[22]</a></td>
            <td><span class="chip chip-warn">PARTIAL</span></td>
            <td><span class="score-bar-track"><span class="score-bar-fill" style="width:85%"></span></span><strong>17</strong></td>
          </tr>
          <tr data-mode="bottom-up">
            <td><strong>#4</strong></td>
            <td><strong>C8. Monthly KPIs &amp; Customs Prints</strong></td>
            <td><span class="chip chip-accent">Bottom-Up</span></td>
            <td>1-4w</td>
            <td>Nowcast quarterly earnings from monthly store/revenue updates (MWG, PNJ, FPT), VAMA autos, VSA steel, and Customs HS codes.</td>
            <td><strong>MWG</strong> Jul 2025 rev +21% YoY (58% of plan in 7M); stock jumped &gt;20% to 78k VND before Q3 print.<a class="fn" href="#s3">[3]</a></td>
            <td><span class="chip chip-ok">VERIFIED</span></td>
            <td><span class="score-bar-track"><span class="score-bar-fill" style="width:85%"></span></span><strong>17</strong></td>
          </tr>
          <tr data-mode="bottom-up">
            <td><strong>#5</strong></td>
            <td><strong>C11. Bond Walls &amp; Group Contagion</strong></td>
            <td><span class="chip chip-accent">Bottom-Up</span></td>
            <td>2-13w</td>
            <td>Build issuer-to-bond-to-bank graph; track coupon/maturity walls; separate sound peers from guilt-by-association selloffs.</td>
            <td>2025 late corporate bonds hit <strong>72.2T VND</strong> (67.8% real estate); <strong>HPX</strong> missed Aug 2025 interest.<a class="fn" href="#s23">[23]</a></td>
            <td><span class="chip chip-ok">VERIFIED</span></td>
            <td><span class="score-bar-track"><span class="score-bar-fill" style="width:80%"></span></span><strong>16</strong></td>
          </tr>
          <tr data-mode="thematic">
            <td><strong>#6</strong></td>
            <td><strong>C4. Foreign Room &amp; ETF Rebalance</strong></td>
            <td><span class="chip chip-warn">Top-Down</span></td>
            <td>1-6w</td>
            <td>Model passive days-of-ADV flow for VN30, VNDiamond, and FTSE 4-tranche inclusion; track reopening FOL room.</td>
            <td>VN30 Q1/25 added <strong>LPB</strong>, cut <strong>POW</strong>; <strong>FPT</strong> FOL opened to 21% after 16.6T VND foreign sales by Jul 2026.<a class="fn" href="#s5">[5]</a></td>
            <td><span class="chip chip-ok">VERIFIED</span></td>
            <td><span class="score-bar-track"><span class="score-bar-fill" style="width:80%"></span></span><strong>16</strong></td>
          </tr>
          <tr data-mode="thematic">
            <td><strong>#7</strong></td>
            <td><strong>C9. Input-Cost &amp; Commodity Spreads</strong></td>
            <td><span class="chip chip-warn">Top-Down</span></td>
            <td>2-13w</td>
            <td>Track weekly spot spreads (hog, HRC/ore, urea, rubber) vs. company cost lag before quarterly margin prints.</td>
            <td><strong>DBC</strong> 4Q24 NPAT +3,575% on 66.5k/kg hogs; <strong>HPG</strong> 4Q25 HRC +148% vol but net margin -2.4 pts on ore.<a class="fn" href="#s26">[26]</a></td>
            <td><span class="chip chip-ok">VERIFIED</span></td>
            <td><span class="score-bar-track"><span class="score-bar-fill" style="width:80%"></span></span><strong>16</strong></td>
          </tr>
          <tr data-mode="bottom-up">
            <td><strong>#8</strong></td>
            <td><strong>C3. Insider &amp; SCIC Supply Events</strong></td>
            <td><span class="chip chip-accent">Bottom-Up</span></td>
            <td>2-8w</td>
            <td>Score insider registration-to-execution ratios; price SCIC auctions against strategic buyer float.</td>
            <td><strong>SMC</strong> chair registered 27.4M rights (Nov 2026), bought 0; SCIC sold 98% VIW (1.23T) &amp; 88% VEC (2.56T).<a class="fn" href="#s27">[27]</a></td>
            <td><span class="chip chip-ok">VERIFIED</span></td>
            <td><span class="score-bar-track"><span class="score-bar-fill" style="width:70%"></span></span><strong>14</strong></td>
          </tr>
          <tr data-mode="thematic">
            <td><strong>#9</strong></td>
            <td><strong>C5. SBV Credit Quotas (Room Tín Dụng)</strong></td>
            <td><span class="chip chip-warn">Top-Down</span></td>
            <td>2-8w</td>
            <td>Map bank-by-bank quota top-ups &times; NIM while flagging rapid credit growers with rising NPLs.</td>
            <td>Dec 2024 top-ups: <strong>VIB</strong> 21.6%, <strong>ACB</strong> 20.69%, <strong>TCB</strong> 20%; 2025 system target 16% (H1 +9.9%).<a class="fn" href="#s28">[28]</a></td>
            <td><span class="chip chip-warn">PARTIAL</span></td>
            <td><span class="score-bar-track"><span class="score-bar-fill" style="width:70%"></span></span><strong>14</strong></td>
          </tr>
          <tr data-mode="thematic">
            <td><strong>#10</strong></td>
            <td><strong>C10. US Tariffs &amp; Trade Remedies</strong></td>
            <td><span class="chip chip-warn">Top-Down</span></td>
            <td>1-13w</td>
            <td>Pre-build ticker US-revenue and HS-code exposure tables to sort domestic names vs. exposed exporters on policy dates.</td>
            <td>Apr 2025 46% tariff shock cut VN-Index -17% in 7 days; <strong>TCM</strong> had 37% US export share; pause drove +40.8% FY25.<a class="fn" href="#s4">[4]</a></td>
            <td><span class="chip chip-ok">VERIFIED</span></td>
            <td><span class="score-bar-track"><span class="score-bar-fill" style="width:70%"></span></span><strong>14</strong></td>
          </tr>
          <tr data-mode="thematic">
            <td><strong>#11</strong></td>
            <td><strong>C6. Real Estate Legal Unblocking</strong></td>
            <td><span class="chip chip-warn">Top-Down</span></td>
            <td>4-13w</td>
            <td>Track project-level construction/sales permits and customer deposits rather than trading broad law headlines.</td>
            <td>Land Law (Aug 2024) sparked 1-day ceiling hits (PDR, DIG, DXG); <strong>DXG</strong> 2025 sales hit 6.18T VND (4.7x YoY).<a class="fn" href="#s29">[29]</a></td>
            <td><span class="chip chip-ok">VERIFIED</span></td>
            <td><span class="score-bar-track"><span class="score-bar-fill" style="width:65%"></span></span><strong>13</strong></td>
          </tr>
          <tr data-mode="thematic">
            <td><strong>#12</strong></td>
            <td><strong>C7. PDP8, EVN Tariffs &amp; Public Capex</strong></td>
            <td><span class="chip chip-warn">Top-Down</span></td>
            <td>1-8w</td>
            <td>Sort utilities by contracted PPA vs. merchant capacity and verified plant COD dates.</td>
            <td>EVN tariff +4.8% (Oct 2024); PDP8 rev. Decision 768 (Apr 2025); <strong>POW</strong> +6.6% on COD print (Mar 2025).<a class="fn" href="#s30">[30]</a></td>
            <td><span class="chip chip-warn">PARTIAL</span></td>
            <td><span class="score-bar-track"><span class="score-bar-fill" style="width:65%"></span></span><strong>13</strong></td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>

  <!-- SECTION 4: CASE STUDIES & FALSE CATALYST TRAPS -->
  <section id="cases" class="panel" style="margin-bottom: 20px;">
    <div class="sec-kicker">Section 4 &middot; Concrete Playbooks &amp; Failure Modes</div>
    <h2>Three Vietnam Case Studies (Weak Agent vs. Deep Agent)</h2>

    <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap:14px; margin:14px 0 22px;">
      <!-- Case 1 -->
      <article class="panel-soft">
        <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:8px;">
          <h3>1. BGE: Audit Reversal (C1)</h3>
          <span class="chip chip-bad">Avoid / Zero Weight</span>
        </div>
        <div style="font-size:13px; display:flex; flex-direction:column; gap:6px;">
          <div><strong>Setup:</strong> Self-prepared FY24 profit of +394B VND looked like a clean renewable turnaround.<a class="fn" href="#s2">[2]</a></div>
          <div><span class="chip chip-bad">Weak Agent</span> Reads headline profit, buys the dip on low P/E.</div>
          <div><span class="chip chip-ok">Deep Agent</span> Flags missed 90-day audit clock, parent BCG stress, and related-party receivables before restatement.</div>
          <div><strong>Outcome:</strong> Audited loss of <strong>-766B VND</strong> (1,160B swing); HNX restricted trading May 2025 &amp; May 2026.<a class="fn" href="#s2">[2]</a></div>
        </div>
      </article>

      <!-- Case 2 -->
      <article class="panel-soft">
        <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:8px;">
          <h3>2. MWG: Monthly Run-Rate (C8)</h3>
          <span class="chip chip-ok">Overweight Long</span>
        </div>
        <div style="font-size:13px; display:flex; flex-direction:column; gap:6px;">
          <div><strong>Setup:</strong> Mid-2025 consensus stayed cautious on electronics margins and Bach Hoa Xanh drag.<a class="fn" href="#s3">[3]</a></div>
          <div><span class="chip chip-bad">Weak Agent</span> Waits for quarterly BCTC; treats monthly prints as noise.</div>
          <div><span class="chip chip-ok">Deep Agent</span> Computes 7M rev (86.5T VND = 58% of 150T plan) + Jul +21% YoY (5th straight beat); upgrades before Q3.</div>
          <div><strong>Outcome:</strong> Stock rose <strong>&gt;20%</strong> to 78,000 VND by 1 Sep 2025; FY25 NPAT hit 7,034B (+89%, 146% of plan).<a class="fn" href="#s3">[3]</a></div>
        </div>
      </article>

      <!-- Case 3 -->
      <article class="panel-soft">
        <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:8px;">
          <h3>3. Apr 2025 Tariff Shock (C10)</h3>
          <span class="chip chip-ok">Relative Sort</span>
        </div>
        <div style="font-size:13px; display:flex; flex-direction:column; gap:6px;">
          <div><strong>Setup:</strong> 2 Apr 2025 US 46% tariff announcement drove VN-Index down 17% (1,320 &rarr; 1,100) in 7 days.<a class="fn" href="#s4">[4]</a></div>
          <div><span class="chip chip-bad">Weak Agent</span> Sells all Vietnam beta or blindly buys beaten-down exporters.</div>
          <div><span class="chip chip-ok">Deep Agent</span> Sorts pre-built US-revenue table: avoids 37% US-exposed textiles (TCM), rotates to domestic demand (MWG).</div>
          <div><strong>Outcome:</strong> 9 Apr pause sparked rebound to 1,784.49 (+40.8% FY25); domestic leaders cleanly outperformed exporters.<a class="fn" href="#s4">[4]</a></div>
        </div>
      </article>
    </div>

    <h3 style="margin-bottom:10px;">Five False Catalysts Where Naive LLM Agents Lose Money</h3>
    <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap:10px;">
      <div class="panel-soft" style="border-top:3px solid var(--bad);">
        <div style="font-weight:700; font-size:13px; margin-bottom:4px;">1. Unaudited Profit Spikes</div>
        <div style="font-size:12px;" class="muted">LTG (-94%), TTF (+3.9B &rarr; -144B), BGE (+394B &rarr; -766B).<a class="fn" href="#s2">[2]</a> <strong>Guardrail:</strong> Trade audited/reviewed prints; penalize late filers.</div>
      </div>
      <div class="panel-soft" style="border-top:3px solid var(--bad);">
        <div style="font-weight:700; font-size:13px; margin-bottom:4px;">2. Zero-Fill Insider Buys</div>
        <div style="font-size:12px;" class="muted">SMC chair registered 27.4M rights, bought 0.<a class="fn" href="#s27">[27]</a> <strong>Guardrail:</strong> Require completion filings and historical fill-rate checks.</div>
      </div>
      <div class="panel-soft" style="border-top:3px solid var(--warn);">
        <div style="font-weight:700; font-size:13px; margin-bottom:4px;">3. Stock-Dividend Illusion</div>
        <div style="font-size:12px;" class="muted">MSB 20% + 20% stock dividends expand share count with zero new cash.<a class="fn" href="#s22">[22]</a> <strong>Guardrail:</strong> Recompute diluted EPS/BVPS.</div>
      </div>
      <div class="panel-soft" style="border-top:3px solid var(--warn);">
        <div style="font-weight:700; font-size:13px; margin-bottom:4px;">4. Aspirational AGM Plans</div>
        <div style="font-size:12px;" class="muted">HAX hit only 22% of its 260B PBT plan.<a class="fn" href="#s21">[21]</a> <strong>Guardrail:</strong> Test required quarterly run-rate immediately at Q1.</div>
      </div>
      <div class="panel-soft" style="border-top:3px solid var(--warn);">
        <div style="font-weight:700; font-size:13px; margin-bottom:4px;">5. Reversing "Room Cạn"</div>
        <div style="font-size:12px;" class="muted">FPT room opened to 21% after 16.6T VND foreign selling.<a class="fn" href="#s5">[5]</a> <strong>Guardrail:</strong> Pair FOL level with net foreign flow direction.</div>
      </div>
    </div>
  </section>

  <!-- SECTION 5: DATA STACK, VAS PITFALLS & HYBRID ARCHITECTURE -->
  <section id="architecture" class="panel" style="margin-bottom: 20px;">
    <div class="sec-kicker">Section 5 &middot; Engineering Blueprint</div>
    <h2>Hybrid Vietnam Alpha Agent Architecture &amp; Data Stack</h2>
    <p class="muted" style="margin:6px 0 16px; font-size:14px;">
      No Vietnamese vendor sells an auditable point-in-time (PIT) database with restatement history.<a class="fn" href="#s24">[24]</a> Winning systems combine official PDFs, broker APIs, commercial MCP feeds, an in-house PIT VAS store, and 2-tier model routing.
    </p>

    <!-- RESPONSIVE INLINE SVG ARCHITECTURE DIAGRAM -->
    <div class="panel-soft" style="margin-bottom:18px; overflow-x:auto;">
      <svg class="arch-svg" viewBox="0 0 980 285" role="img" aria-label="Hybrid Vietnam Alpha Agent Architecture">
        <defs>
          <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--accent)" />
          </marker>
        </defs>

        <!-- Layer 1: Data Sources -->
        <rect x="10" y="14" width="205" height="255" rx="12" fill="var(--surface)" stroke="var(--border)" stroke-width="1.5"/>
        <text x="24" y="38" font-size="11" font-weight="700" fill="var(--accent)">1. DATA &amp; EXECUTION FEEDS</text>
        <rect x="22" y="50" width="181" height="48" rx="8" fill="var(--surface-2)" stroke="var(--border)"/>
        <text x="32" y="70" font-size="12" font-weight="700" fill="var(--text)">Official Portals</text>
        <text x="32" y="86" font-size="10.5" fill="var(--muted)">SSC IDS, HOSE, HNX, VSDC PDFs</text>

        <rect x="22" y="108" width="181" height="48" rx="8" fill="var(--surface-2)" stroke="var(--border)"/>
        <text x="32" y="128" font-size="12" font-weight="700" fill="var(--text)">Commercial + MCP</text>
        <text x="32" y="144" font-size="10.5" fill="var(--muted)">WiData MCP / FiinPro-X MCP</text>

        <rect x="22" y="166" width="181" height="48" rx="8" fill="var(--surface-2)" stroke="var(--border)"/>
        <text x="32" y="186" font-size="12" font-weight="700" fill="var(--text)">Broker APIs (Prices/Exec)</text>
        <text x="32" y="202" font-size="10.5" fill="var(--muted)">SSI FastConnect, DNSE, TCBS</text>

        <rect x="22" y="224" width="181" height="34" rx="8" fill="var(--warn-bg)" stroke="var(--warn)"/>
        <text x="32" y="245" font-size="10.5" font-weight="700" fill="var(--warn)">No vendor has PIT vintages</text>

        <!-- Arrow 1->2 -->
        <line x1="215" y1="140" x2="245" y2="140" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr)"/>

        <!-- Layer 2: Deterministic Core -->
        <rect x="250" y="14" width="215" height="255" rx="12" fill="var(--surface)" stroke="var(--border)" stroke-width="1.5"/>
        <text x="264" y="38" font-size="11" font-weight="700" fill="var(--accent)">2. DETERMINISTIC CORE (T0)</text>
        <rect x="262" y="50" width="191" height="60" rx="8" fill="var(--surface-2)" stroke="var(--border)"/>
        <text x="272" y="70" font-size="12" font-weight="700" fill="var(--text)">Dual OCR + VAS Mapper</text>
        <text x="272" y="86" font-size="10.5" fill="var(--muted)">Circular 99 pre-sales, C11 NPL,</text>
        <text x="272" y="100" font-size="10.5" fill="var(--muted)">A = L + E balance checks</text>

        <rect x="262" y="122" width="191" height="66" rx="8" fill="var(--accent-soft)" stroke="var(--accent)"/>
        <text x="272" y="142" font-size="12" font-weight="700" fill="var(--text)">Immutable PIT Store</text>
        <text x="272" y="158" font-size="10.5" fill="var(--muted)">DuckDB/Postgres + raw PDF hash</text>
        <text x="272" y="173" font-size="10.5" fill="var(--muted)">knowledge_time + supersedes</text>

        <rect x="262" y="198" width="191" height="60" rx="8" fill="var(--surface-2)" stroke="var(--border)"/>
        <text x="272" y="218" font-size="12" font-weight="700" fill="var(--text)">Signed Cutoff Retrieval</text>
        <text x="272" y="234" font-size="10.5" fill="var(--muted)">Blocks restated views &amp; 71%</text>
        <text x="272" y="248" font-size="10.5" fill="var(--muted)">web-search future leakage</text>

        <!-- Arrow 2->3 -->
        <line x1="465" y1="140" x2="495" y2="140" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr)"/>

        <!-- Layer 3: 2-Tier Agent Engine -->
        <rect x="500" y="14" width="230" height="255" rx="12" fill="var(--surface)" stroke="var(--border)" stroke-width="1.5"/>
        <text x="514" y="38" font-size="11" font-weight="700" fill="var(--accent)">3. 2-TIER AGENT ENGINE</text>
        <rect x="512" y="50" width="206" height="60" rx="8" fill="var(--ok-bg)" stroke="var(--ok)"/>
        <text x="522" y="70" font-size="12" font-weight="700" fill="var(--ok)">Tier A: Thematic Sorter (T2)</text>
        <text x="522" y="86" font-size="10.5" fill="var(--text)">1 agent scans 80-112 names/wk</text>
        <text x="522" y="100" font-size="10.5" fill="var(--muted)">Macro, SBV, tariffs, spreads</text>

        <rect x="512" y="122" width="206" height="62" rx="8" fill="var(--ok-bg)" stroke="var(--ok)"/>
        <text x="522" y="142" font-size="12" font-weight="700" fill="var(--ok)">Tier B: Deep Analysts (T2)</text>
        <text x="522" y="158" font-size="10.5" fill="var(--text)">Top 15-25 catalyst names only</text>
        <text x="522" y="172" font-size="10.5" fill="var(--muted)">Audit diffs, AGM math, KPIs</text>

        <rect x="512" y="196" width="206" height="62" rx="8" fill="var(--accent-soft)" stroke="var(--accent)"/>
        <text x="522" y="216" font-size="12" font-weight="700" fill="var(--text)">Sector PM + Red Team (T3)</text>
        <text x="522" y="232" font-size="10.5" fill="var(--muted)">Opus-class adversarial challenge</text>
        <text x="522" y="246" font-size="10.5" fill="var(--muted)">on top 10 weights once/week</text>

        <!-- Arrow 3->4 -->
        <line x1="730" y1="140" x2="760" y2="140" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr)"/>

        <!-- Layer 4: Risk, Execution & Audit -->
        <rect x="765" y="14" width="205" height="255" rx="12" fill="var(--surface)" stroke="var(--border)" stroke-width="1.5"/>
        <text x="779" y="38" font-size="11" font-weight="700" fill="var(--accent)">4. RISK, EXEC &amp; AUDIT</text>
        <rect x="777" y="50" width="181" height="62" rx="8" fill="var(--surface-2)" stroke="var(--border)"/>
        <text x="787" y="70" font-size="12" font-weight="700" fill="var(--text)">Long-Only + VN30F1M</text>
        <text x="787" y="86" font-size="10.5" fill="var(--muted)">10% ADTV cap; 2-3d slicing;</text>
        <text x="787" y="100" font-size="10.5" fill="var(--muted)">20-40% weekly turnover cap</text>

        <rect x="777" y="124" width="181" height="62" rx="8" fill="var(--surface-2)" stroke="var(--border)"/>
        <text x="787" y="144" font-size="12" font-weight="700" fill="var(--text)">VN-4 Factor Attribution</text>
        <text x="787" y="160" font-size="10.5" fill="var(--muted)">4 equal-weight desks; strip</text>
        <text x="787" y="174" font-size="10.5" fill="var(--muted)">Market, Size, E/P, Turnover</text>

        <rect x="777" y="198" width="181" height="60" rx="8" fill="var(--surface-2)" stroke="var(--border)"/>
        <text x="787" y="218" font-size="12" font-weight="700" fill="var(--text)">Citation &amp; Cost Audit</text>
        <text x="787" y="234" font-size="10.5" fill="var(--muted)">Fail any run citing post-cutoff</text>
        <text x="787" y="248" font-size="10.5" fill="var(--muted)">docs; log $/decision</text>
      </svg>
    </div>

    <!-- COST CHART + DATA READINESS TABLE -->
    <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap:16px; margin-bottom:18px; align-items:start;">
      <div class="panel-soft">
        <h3 style="margin-bottom:8px;">Weekly Cost Model: 80 Liquid VN Names (USD/Week)<a class="fn" href="#s25">[25]</a></h3>
        <div class="chart-box-sm">
          <canvas id="costChart"></canvas>
        </div>
        <div style="font-size:12px; margin-top:8px;" class="muted">
          <strong>Key finding:</strong> Data licences ($86-$300/wk) dwarf LLM token spend ($10-$90/wk). Quarterly all-in: Lean <strong>$273</strong>, Base <strong>$1,742</strong>, Institutional <strong>$5,850</strong>.
        </div>
      </div>

      <div class="table-wrap">
        <table class="data-table" style="min-width: 440px;">
          <thead>
            <tr>
              <th>Data Source</th>
              <th>Best Role</th>
              <th>PIT Cap</th>
              <th>Score</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>SSI FastConnect</strong><a class="fn" href="#s24">[24]</a></td>
              <td>Prices + execution (REST/WS)</td>
              <td><span class="chip chip-ok">4/5</span></td>
              <td><strong>16/20</strong></td>
            </tr>
            <tr>
              <td><strong>WiData / WiFeed</strong><a class="fn" href="#s6">[6]</a></td>
              <td>Fundamentals + MCP (from 10M VND/yr)</td>
              <td><span class="chip chip-warn">2/5</span></td>
              <td><strong>15/20</strong></td>
            </tr>
            <tr>
              <td><strong>DNSE / TCBS API</strong><a class="fn" href="#s24">[24]</a></td>
              <td>Realtime depth + order execution</td>
              <td><span class="chip chip-warn">3/5</span></td>
              <td><strong>15/20</strong></td>
            </tr>
            <tr>
              <td><strong>VNDirect Finfo</strong><a class="fn" href="#s24">[24]</a></td>
              <td>Free JSON prices + statement backfill</td>
              <td><span class="chip chip-warn">2/5</span></td>
              <td><strong>15/20</strong></td>
            </tr>
            <tr>
              <td><strong>SSC IDS / VSDC</strong><a class="fn" href="#s24">[24]</a></td>
              <td>Primary dated PDFs &amp; corporate actions</td>
              <td><span class="chip chip-ok">4/5</span></td>
              <td><strong>14/20</strong></td>
            </tr>
            <tr>
              <td><strong>FiinPro-X + MCP</strong><a class="fn" href="#s6">[6]</a></td>
              <td>Deep institutional data (9M VND/mo)</td>
              <td><span class="chip chip-warn">2/5</span></td>
              <td><strong>13/20</strong></td>
            </tr>
            <tr>
              <td><strong>vnstock (OSS)</strong><a class="fn" href="#s24">[24]</a></td>
              <td>Cheap Python prototyping (BYO keys)</td>
              <td><span class="chip chip-bad">1/5</span></td>
              <td><strong>13/20</strong></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- 6 VAS & PIT ENGINEERING PITFALLS -->
    <h3 style="margin-bottom:10px;">Six Vietnam Data &amp; Accounting Traps That Fool US-Trained LLMs</h3>
    <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(270px, 1fr)); gap:10px;">
      <div class="panel-soft">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;">
          <strong>1. Real Estate Pre-Sales (VAS)</strong>
          <span class="chip chip-warn">Circular 99/2025</span>
        </div>
        <p style="margin:0; font-size:12px;" class="muted">
          "Người mua trả tiền trước" is a liability, not revenue; revenue books only at physical handover.<a class="fn" href="#s31">[31]</a> Fix: track deposits separately from handover notices.
        </p>
      </div>
      <div class="panel-soft">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;">
          <strong>2. Bank Restructured NPLs</strong>
          <span class="chip chip-warn">Circular 11/2021</span>
        </div>
        <p style="margin:0; font-size:12px;" class="muted">
          Restructured loans can return to Group 1 after 1-3 months of payment, masking stress.<a class="fn" href="#s32">[32]</a> Fix: compute adjusted NPL adding rescheduled debt.
        </p>
      </div>
      <div class="panel-soft">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;">
          <strong>3. Scanned Vietnamese PDFs</strong>
          <span class="chip chip-bad">OCR Risk</span>
        </div>
        <p style="margin:0; font-size:12px;" class="muted">
          OCR drops diacritics and swaps "." and "," separators in BCTC footnotes.<a class="fn" href="#s24">[24]</a> Fix: dual OCR + deterministic A = L + E reconciliation checks.
        </p>
      </div>
      <div class="panel-soft">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;">
          <strong>4. Restated BCTC Overwrites</strong>
          <span class="chip chip-bad">Look-Ahead</span>
        </div>
        <p style="margin:0; font-size:12px;" class="muted">
          Vendors overwrite unaudited quarters with audited numbers (VAS 29). Fix: append-only PIT store keyed by <code>knowledge_time</code>.
        </p>
      </div>
      <div class="panel-soft">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;">
          <strong>5. Web Search Future Leakage</strong>
          <span class="chip chip-bad">71% Leak Rate</span>
        </div>
        <p style="margin:0; font-size:12px;" class="muted">
          Date-filtered Google search leaks future facts on 71% of queries; CafeF/Vietstock rewrite articles for SEO.<a class="fn" href="#s33">[33]</a> Fix: signed cutoff proxy + primary filing whitelist.
        </p>
      </div>
      <div class="panel-soft">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;">
          <strong>6. FX &amp; Intra-Group Profit</strong>
          <span class="chip chip-warn">Circular 200</span>
        </div>
        <p style="margin:0; font-size:12px;" class="muted">
          Unrealized FX gains (Acct 413) and related-party receivables inflate headline profit without cash.<a class="fn" href="#s24">[24]</a> Fix: deterministic core-earnings bridge before LLM scoring.
        </p>
      </div>
    </div>
  </section>

  <!-- SECTION 6: SOURCES -->
  <footer id="sources" class="panel">
    <div class="sec-kicker">Section 6 &middot; Primary Sources &amp; Citations</div>
    <h2 style="margin-bottom:12px;">Verified Source Index</h2>
    <ol class="source-list">
      <li id="s1">Liu, J., Marks, S., Yang, R. (Nov 2026). <em>Catalyst Bench: Can AI agents generate fundamental alpha?</em> Fundamental Research Labs. <a href="https://fundamentalresearchlabs.com/research/catalyst-bench" target="_blank" rel="noopener">fundamentalresearchlabs.com</a></li>
      <li id="s2">DNSE (24 Mar 2026), BGE +394B to -766B audit swing; HNX Decisions 661 (23 May 2025) &amp; 660 (27 May 2026); Thanh Niên (2 Apr 2024) on LTG/TTF. <a href="https://www.dnse.com.vn/senses/tin-tuc/tu-lai-394-ty-dong-thanh-lo-766-ty-dong-khi-bao-cao-kiem-toan-co-the-bien-ky-vong-thanh-cu-soc-tren-san-35206286" target="_blank" rel="noopener">dnse.com.vn</a> | <a href="https://owa.hnx.vn/ftp/cims/2025/5_W4/000000014998359_Bge.pdf" target="_blank" rel="noopener">HNX PDF</a></li>
      <li id="s3">VnFinance (1 Sep 2025), MWG market cap &gt;115T VND &amp; Jul +21%; MWG 2025 Annual Report (Apr 2026). <a href="https://vnfinance.vn/co-phieu-mwg-tiep-tuc-but-pha-dua-von-hoa-the-gioi-di-dong-vuot-moc-115000-ty-dong-69626.html" target="_blank" rel="noopener">vnfinance.vn</a> | <a href="https://static2.vietstock.vn/data/HOSE/2025/BCTN/VN/MWG_Baocaothuongnien_2025.pdf" target="_blank" rel="noopener">MWG AR 2025</a></li>
      <li id="s4">VNDirect (8 Apr 2025), <em>Thuế đối ứng Trump 2.0</em>; HNX 2025 Annual Report (VN-Index 1,784.49, +40.8%). <a href="https://www.vndirect.com.vn/Cap-nhat-vi-mo_Thue-doi-ung-Trump-2.0_20250408.pdf" target="_blank" rel="noopener">VNDirect PDF</a> | <a href="https://owa.hnx.vn/ftp/cims/2026/4_W3/000000016151381_VI_BaoCaoThuongNien_2025.pdf" target="_blank" rel="noopener">HNX AR 2025</a></li>
      <li id="s5">VnBusiness (20 Jul 2026), FPT 21% open FOL &amp; 16.6T VND foreign sales; DSC VN30 Q1/2025 review. <a href="https://vnbusiness.vn/dong-tien-ngoai-doi-khau-vi-room-ngoai-nhom-bluechip-buoc-vao-cuoc-tai-dinh-hinh.html" target="_blank" rel="noopener">vnbusiness.vn</a> | <a href="https://www.dsc.com.vn/en/bao-cao-phan-tich/bao-cao-etf-ket-qua-chi-so-vn-30-index-q1-2025" target="_blank" rel="noopener">dsc.com.vn</a></li>
      <li id="s6">FiinGroup FiinPro-X Pricing (9M VND/mo) &amp; MCP docs; WiGroup WiData MCP (from 10M VND/yr). Accessed 27 Nov 2026. <a href="https://www.fiinpro.com.vn/Pricing" target="_blank" rel="noopener">fiinpro.com.vn</a> | <a href="https://wigroup.vn/san-pham/widatamcp" target="_blank" rel="noopener">wigroup.vn</a></li>
      <li id="s7">State Securities Commission (5 May 2025), Official launch of KRX trading system. <a href="https://ssc.gov.vn/webcenter/portal/ssc/pages_r/l/chitit?dDocName=APPSSCGOVVN1620154581" target="_blank" rel="noopener">ssc.gov.vn</a></li>
      <li id="s8">Ministry of Finance, Circular 68/2024/TT-BTC (18 Sep 2024, eff. 2 Nov 2024) &amp; Circular 08/2026/TT-BTC (3 Feb 2026). <a href="https://ssc.gov.vn/cs/idcplg?IdcService=GET_FILE&amp;dDocName=APPSSCGOVVN1620148240&amp;dID=153343&amp;filename=Circular+No.68.pdf" target="_blank" rel="noopener">Circular 68 PDF</a> | <a href="https://ssc.gov.vn/webcenter/portal/ubck/pages_r/l/chitit?dDocName=APPSSCGOVVN1620163834" target="_blank" rel="noopener">Circular 08</a></li>
      <li id="s9">Báo Chính Phủ (18 Sep 2026) &amp; LSEG/FTSE Russell FAQ (2026), Secondary Emerging upgrade effective 21 Sep 2026 (4 tranches). <a href="https://baochinhphu.vn/chung-khoan-viet-nam-chinh-thuc-gia-nhap-ro-chi-so-toan-cau-ftse-russell-102260918194839151.htm" target="_blank" rel="noopener">baochinhphu.vn</a> | <a href="https://www.lseg.com/content/dam/ftse-russell/en_us/documents/policy-documents/ftse-faq-document-vietnam-reclassification.pdf" target="_blank" rel="noopener">FTSE FAQ PDF</a></li>
      <li id="s10">Deutsche Bank (2025), <em>Navigating ASEAN 6 Capital Markets</em>; VSDC SBL facility (accessed 27 Nov 2026); Circular 120/2020/TT-BTC. <a href="https://vsdc.vn/en/sd/PAlmuS5bbQC4uNivUFsvDg" target="_blank" rel="noopener">vsdc.vn</a></li>
      <li id="s11">Tuổi Trẻ (23 Nov 2026) &amp; VnEconomy (Oct 2026), HNX-to-HOSE stock migration effective 28 Dec 2026 under Circular 139/2025. <a href="https://tuoitre.vn/toan-bo-co-phieu-tren-hnx-se-chuyen-sang-hose-tu-ngay-28-12-so-luu-y-nha-dau-tu-100261123182145525.htm" target="_blank" rel="noopener">tuoitre.vn</a></li>
      <li id="s12">VNDirect Finfo public price API (4 Sep to 27 Nov 2026, 60 sessions across 1,554 tickers), cross-checked with HSC Q3 2026 report. <a href="https://api-finfo.vndirect.com.vn/v4/stock_prices" target="_blank" rel="noopener">api-finfo.vndirect.com.vn</a></li>
      <li id="s13">FiinGroup (Apr 2025) &amp; OECD Capital Market Review of Viet Nam (2026) (&gt;80% retail); HNX Annual Report 2025 (~70%). <a href="https://www.oecd.org/en/publications/oecd-capital-market-review-of-viet-nam-2026_7a3aeb01-en/full-report/assessment-and-recommendations_836f8353.html" target="_blank" rel="noopener">oecd.org</a></li>
      <li id="s14">State Securities Commission (2 Jun 2026), CCP clearing mechanism targeted for Q1 2027. <a href="https://ssc.gov.vn/webcenter/portal/ubck/pages_r/l/chitit?dDocName=APPSSCGOVVN1620167337" target="_blank" rel="noopener">ssc.gov.vn</a></li>
      <li id="s15">HOSE VNAllshare Factsheet (16 Oct 2026, data as of 30 Sep 2026). <a href="https://static2.vietstock.vn/vietstock/2026/10/16/form_factsheet_mcindices_vn_t10_2026.pdf" target="_blank" rel="noopener">HOSE Factsheet PDF</a></li>
      <li id="s16">HNX Derivatives Market Report (9 Nov 2026): VN30F1M 197,205 contracts/day vs. VN100 futures 179 contracts/day. <a href="https://www.hnx.vn/vi-vn/m-tin-tuc-hnx/HNX%20Derivatives%20market%20in%20October%202026%20Index%20Futures%20trading%20declines%20compared%20to%20the%20previous%20month-60023819-0.html" target="_blank" rel="noopener">hnx.vn</a></li>
      <li id="s17">Decree 253/2026/ND-CP (30 Jun 2026, 0.1% sell PIT) &amp; Shinhan Securities Fee Schedule (27 Mar 2026, 0.15-0.30% online). <a href="https://shinhansec.com.vn/uploads/notification/Service_fees_V_01_04_2026_-update_Phai_sinh.pdf" target="_blank" rel="noopener">shinhansec.com.vn</a></li>
      <li id="s18">Nhà Đầu Tư (Oct 2026, data 30 Sep 2026), record margin debt of 457,500B VND across 78 brokers; Shinhan trading rules (&plusmn;7% HOSE). <a href="https://nhadautu.srtc.org.vn/p/du-no-margin-lap-ky-luc-moi" target="_blank" rel="noopener">nhadautu.srtc.org.vn</a></li>
      <li id="s19">Huang, X., Liu, C., Shu, T. (2023). <em>Factors and anomalies in the Vietnamese stock market</em>, Pacific-Basin Finance Journal 82, 102176 (VN-4 model). <a href="https://www.pbcsf.tsinghua.edu.cn/__local/7/F5/A9/E0366D36DF73499C8CBFB66C505_4D50779F_1C1EEF.pdf" target="_blank" rel="noopener">pbcsf.tsinghua.edu.cn</a></li>
      <li id="s20">Ministry of Finance, Circular 96/2020/TT-BTC Art. 10 (90-day audited FS deadline &amp; 5% variance explanation rule). <a href="https://vanban.org/van-ban/thong-tu-96-2020-tt-btc-cong-bo-thong-tin-thi-truong-chung-khoan/dieu-10" target="_blank" rel="noopener">vanban.org</a></li>
      <li id="s21">Tuổi Trẻ (29 Jan 2026), FY2025 profit plans vs. actuals (FPT 97%, VOS 81%, HAX 22%). <a href="https://tuoitre.vn/kinh-doanh-co-lai-nhieu-ong-lon-van-hut-ke-hoach-nam-2026012917465019.htm" target="_blank" rel="noopener">tuoitre.vn</a></li>
      <li id="s22">Law 56/2024/QH15 (1-yr / 3-yr private placement lock-ups); MSB 2025 Annual Report (20 Apr 2026). <a href="https://www.msb.com.vn/msb-website/2026/04/20260420-MSB-CBTT-Bao-cao-thuong-nien-2025.pdf" target="_blank" rel="noopener">MSB AR 2025</a></li>
      <li id="s23">VnEconomy (26 Jan 2026 &amp; 18 Sep 2025), 72.2T VND late corporate bonds in 2025 &amp; HPX missed coupon. <a href="https://vneconomy.vn/722-nghin-ty-dong-trai-phieu-doanh-nghiep-cham-tra-trong-nam-2025-chu-yeu-nhom-bat-dong-san.htm" target="_blank" rel="noopener">vneconomy.vn</a></li>
      <li id="s24">Developer portals accessed 27 Nov 2026: SSI FastConnect, DNSE OpenAPI, TCBS OpenAPI, vnstock PyPI, Circular 200/2014/TT-BTC, VieDocOCR Benchmark. <a href="https://developers.ssi.com.vn/docs/getting-started/overview" target="_blank" rel="noopener">developers.ssi.com.vn</a> | <a href="https://developers.dnse.com.vn/docs/guide/intro/api_platform/" target="_blank" rel="noopener">developers.dnse.com.vn</a></li>
      <li id="s25">Anthropic Claude Pricing (Sonnet 5.5 $2/$10 per 1M tokens) &amp; Exa Pricing ($4/1k searches), accessed 27 Nov 2026. <a href="https://platform.claude.com/docs/en/about-claude/pricing" target="_blank" rel="noopener">platform.claude.com</a> | <a href="https://exa.ai/pricing" target="_blank" rel="noopener">exa.ai/pricing</a></li>
      <li id="s26">KBSV DBC 4Q2024 update (Jan 2025) &amp; SSI Research HPG update (9 Feb 2026). <a href="https://www.kbsec.com.vn/pic/Service/KBSV_Baocaocapnhat_DBC_4Q2024.pdf" target="_blank" rel="noopener">KBSV PDF</a> | <a href="https://cafefnew.mediacdn.vn/Images/Uploaded/DuLieuDownload/PhanTichBaoCao/HPG_2026_02_09_SSIResearch09022026102731.pdf" target="_blank" rel="noopener">SSI PDF</a></li>
      <li id="s27">DNSE (Nov 2026) on SMC chairman rights registration; BCCL VN Dynamics 2026 (29 Dec 2025) on SCIC VIW/VEC auctions. <a href="https://www.dnse.com.vn/senses/tin-tuc/chu-tich-smc-dang-ky-nhan-chuyen-nhuong-274-trieu-quyen-mua-co-phieu-35304081" target="_blank" rel="noopener">dnse.com.vn</a></li>
      <li id="s28">Vietnambiz (13 Dec 2024) on bank quota top-ups; Báo Chính Phủ (8 Jul 2025) on 2025 16% credit target. <a href="https://baochinhphu.vn/go-tran-tin-dung-lo-trinh-cai-cach-dang-dan-ro-net-10225070819334774.htm" target="_blank" rel="noopener">baochinhphu.vn</a></li>
      <li id="s29">DNSE (16 Aug 2024) on Land Law rally; VFS DXG Report (29 Apr 2026) on 6,176.7B VND 2025 sales. <a href="https://static1.vietstock.vn/edocs/20068/VFS_Bao_cao_ngan_doanh_nghiep_DXG_29042026_7r9x.pdf" target="_blank" rel="noopener">VFS PDF</a></li>
      <li id="s30">MOIT (16 Apr 2025), Decision 768/QD-TTg PDP8 revision; VnExpress (11 Oct 2024), +4.8% EVN tariff; DNSE (18 Mar 2025) on POW. <a href="https://moit.gov.vn/tin-tuc/phat-trien-nang-luong/chinh-thuc-phe-duyet-quy-hoach-dien-viii-dieu-chinh.html" target="_blank" rel="noopener">moit.gov.vn</a></li>
      <li id="s31">Ministry of Finance, Circular 99/2025/TT-BTC (2025), real-estate revenue recognition only upon physical handover. <a href="https://congbao.chinhphu.vn/tai-ve-van-ban-so-99-2025-tt-btc-46529-59646?format=pdf" target="_blank" rel="noopener">congbao.chinhphu.vn</a></li>
      <li id="s32">State Bank of Vietnam, Circular 11/2021/TT-NHNN on debt classification and rescheduling. <a href="https://congbao.chinhphu.vn/tai-ve-van-ban-so-11-2021-tt-nhnn-34146-36525?format=pdf" target="_blank" rel="noopener">congbao.chinhphu.vn</a></li>
      <li id="s33">El Lahib et al. (31 Jan 2026), <em>Temporal Leakage in Search-Engine Date-Filtered Web Retrieval</em>, arXiv:2602.00758 (71% leakage rate). <a href="https://arxiv.org/abs/2602.00758" target="_blank" rel="noopener">arxiv.org</a></li>
    </ol>
  </footer>
</main>

<script>
  const css = getComputedStyle(document.documentElement);
  const cAccent = css.getPropertyValue('--accent').trim();
  const cOk = css.getPropertyValue('--ok').trim();
  const cWarn = css.getPropertyValue('--warn').trim();
  const cBad = css.getPropertyValue('--bad').trim();
  const cMuted = css.getPropertyValue('--chart-text').trim();
  const cGrid = css.getPropertyValue('--chart-grid').trim();

  Chart.defaults.color = cMuted;
  Chart.defaults.font.family = 'Inter, system-ui, sans-serif';
  Chart.defaults.font.size = 11;

  // Chart 1: Catalyst Bench IR
  new Chart(document.getElementById('cbChart'), {
    type: 'bar',
    data: {
      labels: ['Sonnet 5.5\n(Multi)', 'Opus 5.5\n(Multi)', 'Sonnet 5.5\n(Single)', 'GLM 5.3\nFlash', 'GPT-6\nLuna'],
      datasets: [
        {
          label: 'Raw IR (Net)',
          data: [1.53, 1.39, 1.42, 0.49, 0.24],
          backgroundColor: cAccent,
          borderRadius: 6
        },
        {
          label: '20-Factor Adjusted IR',
          data: [1.38, 1.13, null, 0.23, 0.47],
          backgroundColor: [cOk, cOk, cMuted, cBad, cBad],
          borderRadius: 6
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { position: 'top', labels: { boxWidth: 12 } }
      },
      scales: {
        y: {
          beginAtZero: true,
          max: 1.8,
          grid: { color: cGrid },
          title: { display: true, text: 'Annualized Information Ratio' }
        },
        x: { grid: { display: false } }
      }
    },
    plugins: [{
      id: 'randomBar',
      afterDraw(chart) {
        const { ctx, chartArea: { left, right }, scales: { y } } = chart;
        const yPos = y.getPixelForValue(1.08);
        ctx.save();
        ctx.strokeStyle = cWarn;
        ctx.lineWidth = 2;
        ctx.setLineDash([5, 4]);
        ctx.beginPath();
        ctx.moveTo(left, yPos);
        ctx.lineTo(right, yPos);
        ctx.stroke();
        ctx.fillStyle = cWarn;
        ctx.font = '700 11px Inter, system-ui, sans-serif';
        ctx.fillText('95% Random Bar (1.08)', right - 128, yPos - 6);
        ctx.restore();
      }
    }]
  });

  // Chart 2A: Sector Concentration
  new Chart(document.getElementById('sectorChart'), {
    type: 'doughnut',
    data: {
      labels: ['Financials (43.8%)', 'Real Estate (27.4%)', 'Other 6 Sectors (10.4%)', 'Industrials (6.9%)', 'Staples (6.7%)', 'Materials (4.9%)'],
      datasets: [{
        data: [43.77, 27.42, 10.38, 6.88, 6.67, 4.88],
        backgroundColor: [cBad, cWarn, cAccent, cOk, '#5b8fb9', '#8a9a95'],
        borderWidth: 0
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '58%',
      plugins: {
        legend: { position: 'right', labels: { boxWidth: 10, padding: 8 } }
      }
    }
  });

  // Chart 2B: Liquidity Funnel
  new Chart(document.getElementById('liqChart'), {
    type: 'bar',
    data: {
      labels: ['All Tickers', '>= 10B VND', '>= 20B VND', '>= 50B VND', '>= 100B VND'],
      datasets: [{
        label: 'Ticker Count',
        data: [1554, 154, 112, 72, 50],
        backgroundColor: [cMuted, cWarn, cAccent, cOk, cOk],
        borderRadius: 6
      }]
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { type: 'logarithmic', grid: { color: cGrid }, title: { display: true, text: 'Tickers (Log Scale)' } },
        y: { grid: { display: false } }
      }
    }
  });

  // Chart 3: 12 Catalysts Stacked Ranking
  const catData = [
    { id: 'C1 Audit Reversal', mode: 'bottom-up', edge: 5, sig: 5, brd: 4, dat: 5 },
    { id: 'C12 AGM Guidance Math', mode: 'bottom-up', edge: 4, sig: 4, brd: 5, dat: 5 },
    { id: 'C2 Dilution & Lock-Up', mode: 'bottom-up', edge: 4, sig: 3, brd: 5, dat: 5 },
    { id: 'C8 Monthly KPIs', mode: 'bottom-up', edge: 4, sig: 4, brd: 4, dat: 5 },
    { id: 'C11 Bond Walls & Peers', mode: 'bottom-up', edge: 5, sig: 4, brd: 4, dat: 3 },
    { id: 'C4 FOL Room & ETFs', mode: 'thematic', edge: 4, sig: 3, brd: 4, dat: 5 },
    { id: 'C9 Commodity Spreads', mode: 'thematic', edge: 3, sig: 5, brd: 4, dat: 4 },
    { id: 'C3 Insider & SCIC', mode: 'bottom-up', edge: 4, sig: 3, brd: 3, dat: 4 },
    { id: 'C5 SBV Credit Quotas', mode: 'thematic', edge: 3, sig: 3, brd: 4, dat: 4 },
    { id: 'C10 US Tariffs & Trade', mode: 'thematic', edge: 3, sig: 5, brd: 2, dat: 4 },
    { id: 'C6 Real Estate Permits', mode: 'thematic', edge: 3, sig: 4, brd: 3, dat: 3 },
    { id: 'C7 PDP8 & EVN Tariffs', mode: 'thematic', edge: 3, sig: 3, brd: 3, dat: 4 }
  ];

  const catChart = new Chart(document.getElementById('catChart'), {
    type: 'bar',
    data: {
      labels: catData.map(d => d.id),
      datasets: [
        { label: 'Agent Edge', data: catData.map(d => d.edge), backgroundColor: cAccent },
        { label: 'Signal Strength', data: catData.map(d => d.sig), backgroundColor: cOk },
        { label: 'Breadth', data: catData.map(d => d.brd), backgroundColor: cWarn },
        { label: 'Public Data', data: catData.map(d => d.dat), backgroundColor: '#5b8fb9' }
      ]
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: 'top', labels: { boxWidth: 12 } } },
      scales: {
        x: { stacked: true, max: 20, grid: { color: cGrid }, title: { display: true, text: 'Composite Score (Max 20)' } },
        y: { stacked: true, grid: { display: false } }
      }
    }
  });

  // Interactive Filter for Catalysts Chart + Table
  document.querySelectorAll('.filter-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const f = btn.dataset.filter;
      const filtered = f === 'all' ? catData : catData.filter(d => d.mode === f);
      catChart.data.labels = filtered.map(d => d.id);
      catChart.data.datasets[0].data = filtered.map(d => d.edge);
      catChart.data.datasets[1].data = filtered.map(d => d.sig);
      catChart.data.datasets[2].data = filtered.map(d => d.brd);
      catChart.data.datasets[3].data = filtered.map(d => d.dat);
      catChart.update();

      document.querySelectorAll('#catTable tbody tr').forEach(tr => {
        tr.style.display = (f === 'all' || tr.dataset.mode === f) ? '' : 'none';
      });
    });
  });

  // Chart 4: Weekly Cost Breakdown
  new Chart(document.getElementById('costChart'), {
    type: 'bar',
    data: {
      labels: ['Lean ($21/wk)', 'Base ($134/wk)', 'Institutional ($450/wk)'],
      datasets: [
        { label: 'LLM Tokens', data: [10, 30, 90], backgroundColor: cAccent },
        { label: 'Search, OCR & Infra', data: [4, 18, 60], backgroundColor: cOk },
        { label: 'Data Licences', data: [7, 86, 300], backgroundColor: cWarn }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: 'top', labels: { boxWidth: 12 } } },
      scales: {
        x: { stacked: true, grid: { display: false } },
        y: { stacked: true, grid: { color: cGrid }, title: { display: true, text: 'USD / Week' } }
      }
    }
  });
</script>
</body>
</html>
"""

out_file.write_text(html, encoding="utf-8")
print(f"Wrote {out_file} ({out_file.stat().st_size} bytes)")
