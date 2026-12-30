"""vnq.report._assets: inline CSS and JS for the backtest report page.

No external assets: system fonts only, charts are hand-written vanilla JS
drawing inline SVG sized to their container (redrawn on resize).
"""

PAGE_CSS = """
* { box-sizing: border-box; }
:root {
  --bg: #f6f7f8; --surface: #ffffff; --text: #131a22; --muted: #5b6572;
  --border: #d9dee5; --grid: #e4e9ef; --link: #0072b2;
  --good: #067647; --good-bg: #dcf2e4; --bad: #b3261e; --bad-bg: #fbe3e1;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #0f1419; --surface: #171e27; --text: #e8edf2; --muted: #9aa7b4;
    --border: #2c3846; --grid: #26313f; --link: #56b4e9;
    --good: #7fd6a4; --good-bg: #123325; --bad: #ff9d94; --bad-bg: #3d1a16;
  }
}
:root[data-theme="dark"] {
  --bg: #0f1419; --surface: #171e27; --text: #e8edf2; --muted: #9aa7b4;
  --border: #2c3846; --grid: #26313f; --link: #56b4e9;
  --good: #7fd6a4; --good-bg: #123325; --bad: #ff9d94; --bad-bg: #3d1a16;
}
:root[data-theme="light"] {
  --bg: #f6f7f8; --surface: #ffffff; --text: #131a22; --muted: #5b6572;
  --border: #d9dee5; --grid: #e4e9ef; --link: #0072b2;
  --good: #067647; --good-bg: #dcf2e4; --bad: #b3261e; --bad-bg: #fbe3e1;
}
html { -webkit-text-size-adjust: 100%; }
body { margin: 0; background: var(--bg); color: var(--text);
       font-family: -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
       font-size: 16px; line-height: 1.45; }
.wrap { width: 100%; max-width: 880px; margin: 0 auto; padding: 18px 14px 42px; }
.head { display: flex; align-items: flex-start; gap: 12px; }
h1 { font-size: 24px; margin: 2px 0 2px; letter-spacing: -0.01em; }
.subtitle { color: var(--muted); font-size: 15px; margin: 0 0 16px; }
.superseded { margin: 0 0 14px; padding: 10px 14px; border-radius: 10px;
              border: 1px solid var(--bad); background: var(--bad-bg); color: var(--bad);
              font-size: 14px; }
button { font: inherit; color: inherit; }
button:focus-visible, a:focus-visible { outline: 2px solid var(--link); outline-offset: 2px; }
.icon-btn { flex: none; width: 44px; height: 44px; margin-left: auto; border-radius: 50%;
            border: 1px solid var(--border); background: var(--surface); font-size: 19px;
            cursor: pointer; line-height: 1; }
.tiles { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 10px; }
.tile { background: var(--surface); border: 1px solid var(--border); border-radius: 12px;
        padding: 12px; min-width: 0; }
.tlabel { display: block; color: var(--muted); font-size: 12px; font-weight: 700;
          text-transform: uppercase; letter-spacing: 0.04em; }
.tval { display: block; font-size: 26px; font-weight: 800; margin: 3px 0 1px;
        font-variant-numeric: tabular-nums; }
.tsub { display: block; color: var(--muted); font-size: 13px; white-space: nowrap;
        overflow: hidden; text-overflow: ellipsis; }
.gate-row { display: flex; flex-wrap: wrap; gap: 8px 14px; align-items: center; margin: 4px 0 16px; }
.gate-item { display: inline-flex; align-items: center; gap: 7px; font-size: 14px; }
.gate-name { font-weight: 600; }
.gate-badge { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 13px;
              font-weight: 800; border: 1px solid; font-variant-numeric: tabular-nums; }
.gate-fail { color: var(--bad); background: var(--bad-bg); border-color: var(--bad); }
.gate-pass { color: var(--good); background: var(--good-bg); border-color: var(--good); }
.card { background: var(--surface); border: 1px solid var(--border); border-radius: 14px;
        padding: 14px; margin: 0 0 14px; min-width: 0; }
.card-head { display: flex; align-items: baseline; gap: 8px; flex-wrap: wrap; margin-bottom: 8px; }
h2 { font-size: 17px; margin: 0; }
h3 { font-size: 14px; margin: 12px 0 4px; }
sup.fn { color: var(--muted); font-size: 11px; font-weight: 600; margin-left: 4px; }
.section-tools { margin-left: auto; display: inline-flex; gap: 6px; }
.seg-btn { min-height: 36px; padding: 5px 12px; border-radius: 999px; cursor: pointer;
           border: 1px solid var(--border); background: var(--surface); font-size: 13px;
           font-weight: 700; }
.seg-btn.active, .seg-btn[aria-pressed="true"] { background: var(--text); color: var(--surface);
           border-color: var(--text); }
.legend { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 12px; }
.chip { display: inline-flex; align-items: center; gap: 7px; min-height: 38px; padding: 6px 12px;
        border-radius: 999px; border: 1px solid var(--border); background: var(--surface);
        font-size: 13px; font-weight: 600; cursor: pointer; max-width: 100%; }
.chip .dot { width: 11px; height: 11px; border-radius: 50%; flex: none; }
.chip .chip-label { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.chip.off { opacity: 0.42; }
.chart-wrap { position: relative; min-width: 0; }
.chart svg { display: block; touch-action: pan-y; }
.chart text { font-size: 11px; }
.placeholder { color: var(--muted); font-size: 14px; padding: 18px 0; text-align: center; }
.tooltip { position: absolute; top: 6px; z-index: 5; pointer-events: none; min-width: 148px;
           max-width: 216px; background: var(--surface); color: var(--text);
           border: 1px solid var(--border); border-radius: 10px; padding: 8px 10px;
           font-size: 12px; box-shadow: 0 6px 18px rgba(0, 0, 0, 0.18); }
.tt-date { font-weight: 800; margin-bottom: 4px; }
.tt-row { display: flex; align-items: baseline; gap: 6px; }
.tt-dot { width: 8px; height: 8px; border-radius: 50%; flex: none; align-self: center; }
.tt-label { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.tt-val { font-variant-numeric: tabular-nums; font-weight: 700; }
.scroll-x { overflow-x: auto; -webkit-overflow-scrolling: touch; max-width: 100%; }
table { border-collapse: collapse; font-size: 13px; width: 100%; }
th, td { padding: 7px 8px; text-align: right; font-variant-numeric: tabular-nums; }
thead th { color: var(--muted); font-size: 12px; border-bottom: 1px solid var(--border); }
.heatmap thead th:first-child, .leaderboard thead th:nth-child(2) { text-align: left; }
tbody th[scope="row"], tbody td:first-child { text-align: left; }
.heatmap { min-width: 620px; }
.heatmap th[scope="row"] { position: sticky; left: 0; background: var(--surface); font-weight: 600;
           max-width: 116px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.heatmap td { border-radius: 6px; }
.heat-pos { background: rgba(0, 130, 70, var(--a, 0.3)); }
.heat-neg { background: rgba(198, 45, 45, var(--a, 0.3)); }
.heat-empty { color: var(--muted); }
.leaderboard { table-layout: fixed; }
.leaderboard th, .leaderboard td { padding: 7px 5px; overflow: hidden; }
.leaderboard td.series-name { text-align: left; white-space: nowrap; text-overflow: ellipsis; }
.sort-btn { background: none; border: 0; padding: 0; cursor: pointer; color: inherit;
            font: inherit; font-weight: 800; display: inline-flex; gap: 4px; align-items: center; }
.sort-btn .arrow { font-size: 11px; }
.bar-track { display: block; height: 8px; background: var(--grid); border-radius: 999px;
             min-width: 0; overflow: hidden; margin-bottom: 3px; }
.bar-fill { display: block; height: 100%; border-radius: 999px; }
.cost-row { display: grid; grid-template-columns: 92px 1fr 60px; align-items: center; gap: 8px;
            margin: 7px 0; font-size: 13px; }
.cost-track { display: block; height: 11px; background: var(--grid); border-radius: 999px;
              overflow: hidden; min-width: 0; }
.cost-fill { display: block; height: 100%; border-radius: 999px; }
.cost-val { text-align: right; font-weight: 700; font-variant-numeric: tabular-nums; }
footer.footnotes { color: var(--muted); font-size: 13px; margin-top: 20px; }
footer.footnotes ol { margin: 6px 0; padding-left: 22px; }
footer.footnotes li { margin: 3px 0; overflow-wrap: anywhere; }
footer a { color: var(--link); }
.skipped { margin-bottom: 10px; }
.skipped .fn-label { font-weight: 800; color: var(--text); }
.skipped ul { margin: 4px 0; padding-left: 20px; }
@media (min-width: 700px) { .tiles { grid-template-columns: repeat(4, 1fr); } }
@media (max-width: 480px) {
  .wrap { padding: 12px 8px 34px; }
  .card { padding: 11px; border-radius: 12px; }
  h1 { font-size: 21px; }
  .tval { font-size: 23px; }
}
""".strip()

PAGE_JS = r"""
(() => {
"use strict";
const PALETTE = __PALETTE__;
const SVGNS = "http://www.w3.org/2000/svg";
const data = JSON.parse(document.getElementById("bt-data").textContent);
const series = Array.isArray(data.series) ? data.series : [];
const dates = Array.isArray(data.dates) ? data.dates : [];
const hidden = new Set();
let logScale = false;
let scatterX = "mdd";
const $ = (id) => document.getElementById(id);
const isNum = (v) => typeof v === "number" && isFinite(v);
const metricsOf = (s) => (s && s.metrics && typeof s.metrics === "object") ? s.metrics : {};
const colorOf = (i) => PALETTE[i % PALETTE.length];
const labelOf = (s, i) => (s && (s.label || s.id)) || "Series " + (i + 1);
function cssVar(name, fallback) {
  const v = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  return v || fallback;
}
function svgEl(tag, attrs, text) {
  const el = document.createElementNS(SVGNS, tag);
  for (const k in attrs) el.setAttribute(k, attrs[k]);
  if (text !== undefined) el.textContent = text;
  return el;
}
function styleOf(s) {
  if (s.kind === "strategy") return { w: 3, dash: "" };
  if (s.kind === "fund") return { w: 1.3, dash: "" };
  if (s.kind === "blend") return { w: 1.9, dash: "" };
  if (s.kind === "etf" || s.kind === "index") return { w: 1.9, dash: "6 4" };
  return { w: 1.6, dash: "" };
}
function fmtPct(v, digits) {
  if (!isNum(v)) return "—";
  return (v * 100).toFixed(digits === undefined ? 1 : digits) + "%";
}
function fmtNum(v) {
  if (!isNum(v)) return "—";
  const r = Math.round(v * 100) / 100;
  return String(r);
}
function niceTicks(min, max, count) {
  if (!isFinite(min) || !isFinite(max)) return [];
  if (min === max) { min -= 1; max += 1; }
  const span = max - min;
  let step = Math.pow(10, Math.floor(Math.log10(span / count)));
  const err = (span / count) / step;
  if (err >= 7.5) step *= 10; else if (err >= 3.5) step *= 5; else if (err >= 1.5) step *= 2;
  const ticks = [];
  for (let v = Math.ceil(min / step) * step; v <= max + step * 1e-9; v += step) {
    ticks.push(Math.round(v * 1e10) / 1e10);
  }
  return ticks;
}
function logTicks(minV, maxV) {
  const ticks = [];
  const lo = Math.floor(Math.log10(Math.max(minV, 1e-9)));
  const hi = Math.ceil(Math.log10(Math.max(maxV, minV * 10)));
  [1, 2, 5].forEach((m) => {
    for (let k = lo; k <= hi; k++) {
      const v = m * Math.pow(10, k);
      if (v >= minV * 0.999 && v <= maxV * 1.001) ticks.push(v);
    }
  });
  return ticks.sort((a, b) => a - b);
}
function yearTicks() {
  const out = [];
  let prev = null;
  dates.forEach((d, i) => {
    const y = String(d).slice(0, 4);
    if (y !== prev) { out.push({ i, y }); prev = y; }
  });
  return out;
}
function placeholder(el) {
  el.innerHTML = "";
  const div = document.createElement("div");
  div.className = "placeholder";
  div.textContent = "—";
  el.appendChild(div);
}

function drawLineChart(containerId, tooltipId, key, isDD, ariaLabel) {
  const container = $(containerId);
  if (!container) return;
  const tooltip = $(tooltipId);
  container.innerHTML = "";
  const n = dates.length;
  if (n === 0 || series.length === 0) { placeholder(container); return; }
  const w = container.clientWidth || 360;
  const h = isDD ? (w > 700 ? 240 : 210) : (w > 700 ? 340 : 300);
  const L = 48, R = 10, T = 10, B = 26;
  const plotW = Math.max(40, w - L - R), plotH = Math.max(40, h - T - B);
  const useLog = !isDD && logScale;
  const trans = (v) => (useLog ? Math.log10(v) : v);
  const vals = [];
  series.forEach((s, i) => {
    if (hidden.has(i) || !Array.isArray(s[key])) return;
    s[key].forEach((v) => {
      if (isNum(v) && (isDD || v > 0)) vals.push(trans(v));
    });
  });
  if (!vals.length) { placeholder(container); return; }
  let lo = Math.min.apply(null, vals), hi = Math.max.apply(null, vals);
  if (isDD) { hi = 0; lo = Math.min(0, lo); if (lo === 0) lo = -0.05; lo = lo * 1.08 - 0.005; }
  else if (useLog) { lo = Math.floor(lo); hi = Math.ceil(hi); if (hi <= lo) hi = lo + 1; }
  else { lo = Math.min(0, lo); hi = hi * 1.06; if (hi <= lo) hi = lo + 1; }
  const xOf = (i) => L + (n === 1 ? 0 : (i / (n - 1)) * plotW);
  const yOf = (tv) => T + (1 - (tv - lo) / (hi - lo)) * plotH;
  const svg = svgEl("svg", {
    width: w, height: h, viewBox: "0 0 " + w + " " + h,
    role: "img", "aria-label": ariaLabel,
  });
  const gridCol = cssVar("--grid", "#e4e9ef");
  const mutCol = cssVar("--muted", "#5b6572");
  const textCol = cssVar("--text", "#131a22");
  const ticks = useLog && !isDD
    ? logTicks(Math.pow(10, lo), Math.pow(10, hi)).map((v) => ({ v: Math.log10(v), label: fmtNum(v) }))
    : niceTicks(lo, hi, 5).map((v) => ({ v, label: isDD ? fmtPct(v, 0) : fmtNum(v) }));
  ticks.forEach((t) => {
    const y = yOf(t.v);
    const isZero = isDD && Math.abs(t.v) < 1e-12;
    svg.appendChild(svgEl("line", { x1: L, x2: L + plotW, y1: y, y2: y,
      stroke: isZero ? cssVar("--border", "#d9dee5") : gridCol,
      "stroke-width": isZero ? 1.4 : 1 }));
    svg.appendChild(svgEl("text", { x: L - 6, y: y + 4, "text-anchor": "end",
      "font-size": 11, fill: mutCol }, t.label));
  });
  yearTicks().forEach((t) => {
    const x = xOf(t.i);
    svg.appendChild(svgEl("line", { x1: x, x2: x, y1: T + plotH, y2: T + plotH + 4,
      stroke: mutCol, "stroke-width": 1 }));
    svg.appendChild(svgEl("text", { x, y: h - 7, "text-anchor": "middle",
      "font-size": 11, fill: mutCol }, t.y));
  });
  series.forEach((s, i) => {
    if (hidden.has(i) || !Array.isArray(s[key])) return;
    const st = styleOf(s);
    let d = "", pen = false;
    const lim = Math.min(s[key].length, n);
    for (let j = 0; j < lim; j++) {
      const v = s[key][j];
      if (!isNum(v) || (!isDD && v <= 0)) { pen = false; continue; }
      d += (pen ? "L" : "M") + xOf(j).toFixed(1) + " " + yOf(trans(v)).toFixed(1);
      pen = true;
    }
    if (!d) return;
    const attrs = { d, fill: "none", stroke: colorOf(i), "stroke-width": st.w,
      "stroke-linejoin": "round", "stroke-linecap": "round" };
    if (st.dash) attrs["stroke-dasharray"] = st.dash;
    svg.appendChild(svgEl("path", attrs));
  });
  const cross = svgEl("line", { x1: 0, x2: 0, y1: T, y2: T + plotH, stroke: mutCol,
    "stroke-width": 1, "stroke-dasharray": "3 3", opacity: 0, class: "crosshair" });
  svg.appendChild(cross);
  const dots = series.map((s, i) => {
    const c = svgEl("circle", { r: 4, fill: colorOf(i), stroke: cssVar("--surface", "#fff"),
      "stroke-width": 1.5, opacity: 0 });
    svg.appendChild(c);
    return c;
  });
  const overlay = svgEl("rect", { x: L, y: T, width: plotW, height: plotH, fill: "transparent" });
  svg.appendChild(overlay);
  container.appendChild(svg);
  function showAt(clientX) {
    const rect = svg.getBoundingClientRect();
    const px = clientX - rect.left;
    let idx = n === 1 ? 0 : Math.round(((px - L) / plotW) * (n - 1));
    idx = Math.max(0, Math.min(n - 1, idx));
    const cx = xOf(idx);
    cross.setAttribute("x1", cx); cross.setAttribute("x2", cx); cross.setAttribute("opacity", 1);
    if (tooltip) {
      tooltip.innerHTML = "";
      tooltip.hidden = false;
      const head = document.createElement("div");
      head.className = "tt-date";
      head.textContent = dates[idx];
      tooltip.appendChild(head);
      series.forEach((s, i) => {
        if (hidden.has(i) || !Array.isArray(s[key])) { dots[i].setAttribute("opacity", 0); return; }
        const v = idx < s[key].length ? s[key][idx] : null;
        if (!isNum(v) || (!isDD && v <= 0)) { dots[i].setAttribute("opacity", 0); return; }
        dots[i].setAttribute("cx", cx);
        dots[i].setAttribute("cy", yOf(trans(v)));
        dots[i].setAttribute("opacity", 1);
        const row = document.createElement("div");
        row.className = "tt-row";
        const dot = document.createElement("span");
        dot.className = "tt-dot"; dot.style.background = colorOf(i);
        const lab = document.createElement("span");
        lab.className = "tt-label"; lab.textContent = labelOf(s, i);
        const val = document.createElement("span");
        val.className = "tt-val";
        val.textContent = isDD ? fmtPct(v, 1) : v.toFixed(2);
        row.appendChild(dot); row.appendChild(lab); row.appendChild(val);
        tooltip.appendChild(row);
      });
      const wrapW = container.clientWidth || w;
      tooltip.style.left = (cx > wrapW - 200 ? Math.max(4, cx - 176) : cx + 12) + "px";
    }
  }
  function hideTip() {
    cross.setAttribute("opacity", 0);
    dots.forEach((c) => c.setAttribute("opacity", 0));
    if (tooltip) tooltip.hidden = true;
  }
  overlay.addEventListener("pointermove", (e) => showAt(e.clientX));
  overlay.addEventListener("pointerdown", (e) => showAt(e.clientX));
  overlay.addEventListener("pointerleave", hideTip);
}

function metricOr(s, key) {
  const m = metricsOf(s);
  if (isNum(m[key])) return m[key];
  if (key === "mdd" && Array.isArray(s.dd)) {
    const v = s.dd.filter(isNum);
    if (v.length) return Math.min.apply(null, v);
  }
  return null;
}

function drawScatter() {
  const container = $("scatter-chart");
  if (!container) return;
  container.innerHTML = "";
  const pts = [];
  series.forEach((s, i) => {
    const cy = metricsOf(s).cagr;
    let xv = scatterX === "vol" ? metricOr(s, "vol") : metricOr(s, "mdd");
    if (scatterX !== "vol" && isNum(xv)) xv = Math.abs(xv);
    if (isNum(cy) && isNum(xv)) pts.push({ s, i, x: xv, y: cy });
  });
  if (!pts.length) { placeholder(container); return; }
  const w = container.clientWidth || 360;
  const h = w > 700 ? 330 : 290;
  const L = 48, R = 14, T = 12, B = 32;
  const plotW = Math.max(40, w - L - R), plotH = Math.max(40, h - T - B);
  const xMax = Math.max(0.05, Math.max.apply(null, pts.map((p) => p.x)) * 1.12);
  let yMin = Math.min(0, Math.min.apply(null, pts.map((p) => p.y)));
  let yMax = Math.max(0, Math.max.apply(null, pts.map((p) => p.y)));
  if (yMax - yMin < 1e-9) { yMax += 0.01; yMin -= 0.01; }
  yMax += (yMax - yMin) * 0.08; yMin -= (yMax - yMin) * 0.08;
  const xOf = (v) => L + (v / xMax) * plotW;
  const yOf = (v) => T + (1 - (v - yMin) / (yMax - yMin)) * plotH;
  const svg = svgEl("svg", { width: w, height: h, viewBox: "0 0 " + w + " " + h,
    role: "img", "aria-label": "Risk vs return" });
  const gridCol = cssVar("--grid", "#e4e9ef");
  const mutCol = cssVar("--muted", "#5b6572");
  const surf = cssVar("--surface", "#fff");
  niceTicks(0, xMax, 4).forEach((v) => {
    const x = xOf(v);
    svg.appendChild(svgEl("line", { x1: x, x2: x, y1: T, y2: T + plotH, stroke: gridCol, "stroke-width": 1 }));
    svg.appendChild(svgEl("text", { x, y: h - 18, "text-anchor": "middle", "font-size": 11, fill: mutCol }, fmtPct(v, 0)));
  });
  niceTicks(yMin, yMax, 4).forEach((v) => {
    const y = yOf(v);
    svg.appendChild(svgEl("line", { x1: L, x2: L + plotW, y1: y, y2: y, stroke: gridCol, "stroke-width": 1 }));
    svg.appendChild(svgEl("text", { x: L - 6, y: y + 4, "text-anchor": "end", "font-size": 11, fill: mutCol }, fmtPct(v, 0)));
  });
  if (yMin < 0 && yMax > 0) {
    svg.appendChild(svgEl("line", { x1: L, x2: L + plotW, y1: yOf(0), y2: yOf(0),
      stroke: cssVar("--border", "#d9dee5"), "stroke-width": 1.4 }));
  }
  svg.appendChild(svgEl("text", { x: L + plotW, y: h - 3, "text-anchor": "end",
    "font-size": 11, fill: mutCol }, scatterX === "vol" ? "Vol" : "MaxDD"));
  const placed = pts.map((p) => [xOf(p.x) - 6, yOf(p.y) - 6, xOf(p.x) + 6, yOf(p.y) + 6]);
  pts.forEach((p) => {
    const x = xOf(p.x), y = yOf(p.y);
    let text = labelOf(p.s, p.i)
      .replace(" momentum low-vol", "").replace(" ETF trend", "")
      .replace("Blend ex-DCDE", "Blend ex").replace("Blend with DCDE", "Blend +DCDE")
      .replace(" momentum", "").replace(" low-vol", "").replace(" trend", "");
    if (text.length > 20) text = text.slice(0, 19) + "…";
    const tw = text.length * 6.1 + 4;
    const cands = [
      { dx: 8, dy: -8, anchor: "start" }, { dx: 8, dy: 17, anchor: "start" },
      { dx: -8, dy: -8, anchor: "end" }, { dx: -8, dy: 17, anchor: "end" },
      { dx: 0, dy: -11, anchor: "middle" }, { dx: 0, dy: 20, anchor: "middle" },
      { dx: 14, dy: 5, anchor: "start" }, { dx: -14, dy: 5, anchor: "end" },
      { dx: 18, dy: -16, anchor: "start" }, { dx: -18, dy: -16, anchor: "end" },
      { dx: 18, dy: 24, anchor: "start" }, { dx: -18, dy: 24, anchor: "end" },
      { dx: 0, dy: -22, anchor: "middle" }, { dx: 0, dy: 32, anchor: "middle" },
    ];
    let chosen = cands[0], chosenBox = null, best = null, bestBox = null, bestScore = Infinity;
    for (const c of cands) {
      const lx = x + c.dx, ly = y + c.dy;
      const left = c.anchor === "start" ? lx : c.anchor === "end" ? lx - tw : lx - tw / 2;
      const box = [left, ly - 10, left + tw, ly + 3];
      const inside = box[0] >= L - 2 && box[2] <= L + plotW + 2 && box[1] >= T - 2 && box[3] <= T + plotH + 2;
      if (!inside) continue;
      let score = 0;
      placed.forEach((b, bi) => {
        if (!(box[2] + 2 < b[0] || box[0] - 2 > b[2] || box[3] + 2 < b[1] || box[1] - 2 > b[3])) {
          score += bi < pts.length ? 1 : 3;
        }
      });
      if (score === 0) { chosen = c; chosenBox = box; break; }
      if (score < bestScore) { bestScore = score; best = c; bestBox = box; }
    }
    if (!chosenBox && best) { chosen = best; chosenBox = bestBox; }
    if (!chosenBox) {
      const lx0 = x + 8;
      chosenBox = [lx0, y - 18, lx0 + tw, y - 5];
    }
    placed.push(chosenBox);
    svg.appendChild(svgEl("circle", { cx: x, cy: y, r: 5, fill: colorOf(p.i),
      stroke: surf, "stroke-width": 1.4 }));
    svg.appendChild(svgEl("text", { x: x + chosen.dx, y: y + chosen.dy, "text-anchor": chosen.anchor,
      "font-size": 11, fill: cssVar("--text", "#131a22"), "font-weight": 600 }, text));
  });
  container.appendChild(svg);
}

function drawGrowth() { drawLineChart("growth-chart", "growth-tooltip", "nav", false, "Growth of 1"); }
function drawDrawdown() { drawLineChart("drawdown-chart", "drawdown-tooltip", "dd", true, "Drawdown"); }
function drawAll() { drawGrowth(); drawDrawdown(); drawScatter(); }

function buildLegend() {
  const legend = $("legend");
  if (!legend) return;
  legend.innerHTML = "";
  series.forEach((s, i) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "chip";
    btn.dataset.idx = i;
    btn.setAttribute("aria-pressed", "true");
    if (s.kind) btn.title = s.kind;
    const dot = document.createElement("span");
    dot.className = "dot"; dot.style.background = colorOf(i);
    const lab = document.createElement("span");
    lab.className = "chip-label"; lab.textContent = labelOf(s, i);
    btn.appendChild(dot); btn.appendChild(lab);
    btn.addEventListener("click", () => {
      if (hidden.has(i)) hidden.delete(i); else hidden.add(i);
      btn.classList.toggle("off", hidden.has(i));
      btn.setAttribute("aria-pressed", String(!hidden.has(i)));
      drawGrowth(); drawDrawdown();
    });
    legend.appendChild(btn);
  });
}

function bindToggles() {
  const logBtn = $("log-toggle");
  if (logBtn) logBtn.addEventListener("click", () => {
    logScale = !logScale;
    logBtn.setAttribute("aria-pressed", String(logScale));
    logBtn.classList.toggle("active", logScale);
    drawGrowth();
  });
  document.querySelectorAll(".scatter-x-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      scatterX = btn.dataset.x === "vol" ? "vol" : "mdd";
      document.querySelectorAll(".scatter-x-btn").forEach((b) => {
        const on = b === btn;
        b.setAttribute("aria-pressed", String(on));
        b.classList.toggle("active", on);
      });
      drawScatter();
    });
  });
  const themeBtn = $("theme-toggle");
  if (themeBtn) themeBtn.addEventListener("click", () => {
    const root = document.documentElement;
    const dark = root.dataset.theme === "dark" ||
      (!root.dataset.theme && window.matchMedia("(prefers-color-scheme: dark)").matches);
    root.dataset.theme = dark ? "light" : "dark";
    drawAll();
  });
}

function bindSort() {
  const table = $("leaderboard-table");
  if (!table) return;
  const tbody = table.querySelector("tbody");
  if (!tbody) return;
  let curKey = "cagr", curDir = -1;
  table.querySelectorAll("[data-sort]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const key = btn.dataset.sort;
      if (key === curKey) curDir = -curDir;
      else { curKey = key; curDir = key === "label" ? 1 : -1; }
      const rows = Array.from(tbody.querySelectorAll("tr"));
      rows.sort((a, b) => {
        if (curKey === "label") {
          return curDir * String(a.dataset.label || "").localeCompare(String(b.dataset.label || ""));
        }
        const av = parseFloat(a.dataset[curKey]), bv = parseFloat(b.dataset[curKey]);
        const aNull = !isFinite(av), bNull = !isFinite(bv);
        if (aNull && bNull) return 0;
        if (aNull) return 1;
        if (bNull) return -1;
        return curDir * (av - bv);
      });
      rows.forEach((r, idx) => {
        tbody.appendChild(r);
        const rank = r.querySelector(".rank");
        if (rank) rank.textContent = String(idx + 1);
      });
      table.querySelectorAll("th").forEach((th) => th.removeAttribute("aria-sort"));
      const th = btn.closest("th");
      if (th) th.setAttribute("aria-sort", curDir > 0 ? "ascending" : "descending");
      table.querySelectorAll(".sort-btn .arrow").forEach((a) => { a.textContent = ""; });
      const arrow = btn.querySelector(".arrow");
      if (arrow) arrow.textContent = curDir > 0 ? "▲" : "▼";
    });
  });
}

buildLegend();
bindToggles();
bindSort();
drawAll();
let rafId = 0;
window.addEventListener('resize', () => {
  if (rafId) cancelAnimationFrame(rafId);
  rafId = requestAnimationFrame(() => { rafId = 0; drawAll(); });
});
})();
""".strip()
