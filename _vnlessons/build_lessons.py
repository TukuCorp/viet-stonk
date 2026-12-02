"""Build .lavish/2026-11-28-vietnam-lessons.html from data.json (facts) + copy.md (prose slots)."""
import html, json, re, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).parent
ROOT = HERE.parent
OUT = ROOT / ".lavish" / "2026-11-28-vietnam-lessons.html"
data = json.loads((HERE / "data.json").read_text(encoding="utf-8"))
copy_path = HERE / ("copy.md" if (HERE / "copy.md").exists() else "copy-draft.md")
CSS = (HERE / "template.css").read_text(encoding="utf-8")
SRC_IDS = {s["id"] for s in data["sources"]}
used = set()


def parse_copy(text):
    """Slots: '## slot-id' then either plain text or 'key: value' lines."""
    slots = {}
    for m in re.finditer(r"^## (\S+)\n(.*?)(?=^## |\Z)", text, re.S | re.M):
        sid, body = m.group(1), m.group(2).strip()
        kv = dict(re.findall(r"^(title|body|rule|layer|meta|watch): *(.+)$", body, re.M))
        slots[sid] = kv if kv else body
    return slots


C = parse_copy(copy_path.read_text(encoding="utf-8"))


def fn(text):
    """Escape, then turn [n] / [n,m] into footnote links; fail on unknown ids."""
    t = html.escape(text, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)

    def rep(m):
        out = []
        for n in m.group(1).replace(" ", "").split(","):
            n = int(n)
            if n not in SRC_IDS:
                raise SystemExit(f"unknown source id {n} in: {text[:60]}")
            used.add(n)
            out.append(f'<a class="fn" href="#s{n}">{n}</a>')
        return "".join(out)
    return re.sub(r"\[(\d+(?:,\s*\d+)*)\]", rep, t)


def slot(sid, key=None):
    v = C.get(sid)
    if v is None:
        raise SystemExit(f"missing copy slot {sid}")
    return fn(v[key] if key else v) if key or isinstance(v, str) else v


def tiles(items):
    out = []
    for t in items:
        srcs = "".join(f'<a class="fn" href="#s{s}">{s}</a>' for s in t["src"])
        used.update(t["src"])
        out.append(f'<div class="tile {t.get("tone","")}"><span class="v">{html.escape(t["value"])}</span>'
                   f'<span class="l">{fn(C.get(t["slot"], t.get("label","")))}{srcs}</span></div>')
    return '<div class="tiles">' + "".join(out) + "</div>"


def cards(prefix):
    ids = sorted((k for k in C if k.startswith(prefix + "-")), key=lambda k: int(k.split("-")[-1]))
    out = []
    for k in ids:
        c = C[k]
        layer = c.get("layer", "T2").split()[0]
        meta = f'<span class="meta">{fn(c["meta"])}</span>' if "meta" in c else ""
        watch = f'<p class="small muted"><b>Falsifier:</b> {fn(c["watch"])}</p>' if "watch" in c else ""
        out.append(f'<article class="card" data-layer="{layer}">{meta}<h3>{fn(c["title"])}</h3><p>{fn(c["body"])}</p>{watch}'
                   f'<div class="rule"><span class="chip {layer}">{html.escape(c.get("layer","T2"))}</span> <b>Rule</b> {fn(c["rule"])}</div></article>')
        RULES.append((k, c))
    return '<div class="cards">' + "".join(out) + "</div>"


RULES = []


def table(cols, rows, cls="stackable"):
    head = "".join(f"<th>{html.escape(c)}</th>" for c in cols)
    body = "".join("<tr>" + "".join(f'<td data-l="{html.escape(cols[i])}"{cell[1] if isinstance(cell, tuple) else ""}>{cell[0] if isinstance(cell, tuple) else cell}</td>' for i, cell in enumerate(r)) + "</tr>" for r in rows)
    return f'<div class="tw"><table class="t {cls}"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def srcs(ids):
    used.update(ids)
    return "".join(f'<a class="fn" href="#s{s}">{s}</a>' for s in ids)


D = data
ep = D["episodes"]
# Recompute drawdown so page numbers come from levels, not typed strings.
for e in ep:
    e.setdefault("dd", round((e["trough"] - e["peak"]) / e["peak"] * 100, 1))  # source-stated dd wins when peak is implied

rail = """<svg class="rail" viewBox="0 0 760 120" role="img" aria-label="Recurring Vietnam boom-bust cycle">
<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--muted)"/></marker></defs>
""" + "".join(
    f'<rect x="{10 + i*188}" y="20" width="168" height="62" rx="10" fill="var({fill})" stroke="var(--border)"/>'
    f'<text x="{94 + i*188}" y="46" text-anchor="middle" font-size="14" font-weight="700" fill="var(--text)">{html.escape(a)}</text>'
    f'<text x="{94 + i*188}" y="66" text-anchor="middle" font-size="11.5" fill="var(--muted)">{html.escape(b)}</text>'
    + (f'<line x1="{180 + i*188}" y1="51" x2="{196 + i*188}" y2="51" stroke="var(--muted)" stroke-width="2" marker-end="url(#ar)"/>' if i < 3 else "")
    for i, (a, b, fill) in enumerate(D["rail"])
) + '<path d="M 680 84 C 680 112, 94 112, 94 86" fill="none" stroke="var(--muted)" stroke-dasharray="4 4" stroke-width="1.5" marker-end="url(#ar)"/>' \
  '<text x="387" y="114" text-anchor="middle" font-size="11" fill="var(--muted)">repeats every 3-5 years</text></svg>'

ep_rows = [[f'<b>{html.escape(e["name"])}</b>', (html.escape(e["peak_txt"]) if e.get("peak_txt") else f'{e["peak"]:,}') + f' ({e["peak_date"]})', f'{e["trough"]:,} ({e["trough_date"]})',
            (f'{e["dd"]}%', ' class="against"'), html.escape(str(e.get("recover", "n/a"))), fn(e["trigger"]) + srcs(e["src"])] for e in ep]

sb = D.get("scoreboard", [])
show_sb = len([r for r in sb if r.get("actual")]) >= 4
for r in sb:
    r["err"] = round((r["target"] - r["actual"]) / r["actual"] * 100, 1) if r.get("actual") else None

views = D["views"]
mx = D["matrix"]
mx_rows = [[f'<b>{html.escape(r["theme"])}</b>'] + [(html.escape(r["cells"][h]["s"]) + srcs(r["cells"][h]["src"]), f' class="{r["cells"][h]["s"].lower()}"') if h in r["cells"] else "n/a" for h in mx_cols] for mx_cols in [D["matrix_cols"]] for r in mx]

lane = "".join(f'<div class="ms"><span class="d">{html.escape(m["date"])}</span><span class="chip {m["status"]}">{m["status"].upper()}</span><p>{fn(m["event"])}{srcs(m["src"])}</p></div>' for m in D["catalysts"])

lessons_html, insights_html, foresights_html = cards("lesson"), cards("insight"), cards("foresight")
rule_rows = [[f'<span class="chip {c.get("layer","T2").split()[0]}">{html.escape(c.get("layer","T2"))}</span>', fn(c["rule"]), html.escape(k.split("-")[0].title())] for k, c in RULES]
rulebook = table(["Layer", "Rule", "From"], rule_rows).replace("<tr><td", "<tr data-layer><td")
rulebook = re.sub(r'<tr data-layer><td data-l="Layer"><span class="chip (T\d)', r'<tr data-layer="\1"><td data-l="Layer"><span class="chip \1', rulebook)

src_list_fn = lambda: "".join(f'<li id="s{s["id"]}">{html.escape(s["org"])}, “{html.escape(s["title"])}”, {html.escape(s["date"])}. <a href="{html.escape(s["url"])}" target="_blank" rel="noopener">{html.escape(re.sub(r"^https?://(www\.)?", "", s["url"])[:70])}</a>'
                   + (f' <span class="label">{s["label"]}</span>' if s.get("label") and s["label"] != "VERIFIED" else "") + "</li>"
                   for s in sorted(D["sources"], key=lambda s: s["id"]) if s["id"] in used)

chart_data = {
    "ep": {"labels": [e["short"] for e in ep], "dd": [e["dd"] for e in ep], "rec": [e.get("recover_m") for e in ep], "ttt": [e.get("months_to_trough") for e in ep]},
    "macro": D["macro"],
    "sb": [{"desk": r["desk"], "year": r["year"], "err": r["err"], "target": r["target"], "actual": r["actual"]} for r in sb if r["err"] is not None],
    "views": views,
    "close": 1653.90,  # 27 Nov 2026 close, source 13
}

page = f"""<title>Vietnam Market Memory</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=JetBrains+Mono:wght@500;700&family=Space+Grotesk:wght@500;700&display=swap">
<style>
{CSS}</style>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.7/dist/chart.umd.min.js"></script>
<div class="wrap">
<header class="hero">
  <span class="kicker">Vietnam equities · lessons, insights, foresights · as of {html.escape(D["asof"])}</span>
  <h1>{slot("hero-title")}</h1>
  <p class="lede">{slot("hero-sub")}</p>
  {tiles(D["tiles"])}
  <p class="companion">{slot("companion")}</p>
  <nav class="nav" aria-label="Sections"><a href="#lessons">I · Lessons</a><a href="#insights">II · Insights</a><a href="#foresights">III · Foresights</a><a href="#rulebook">IV · Agent rulebook</a><a href="#sources">Sources</a></nav>
</header>

<section class="act" id="lessons">
  <div class="act-head"><span class="kicker">Act I · Lessons · 2007-2025</span><h2>{slot("act1-title")}</h2><p class="lede">{slot("act1-sub")}</p></div>
  <div class="two">
    <div class="panel"><h3>{slot("chart-dd-title")}</h3><div class="chart"><canvas id="ddChart" aria-label="Drawdown by episode"></canvas></div><p class="cap">{slot("chart-dd-cap")}</p></div>
    <div class="panel"><h3>{slot("chart-rec-title")}</h3><div class="chart"><canvas id="recChart" aria-label="Months to trough and to recover"></canvas></div><p class="cap">{slot("chart-rec-cap")}</p></div>
  </div>
  <div class="panel"><h3>{slot("rail-title")}</h3><div class="tw">{rail}</div><p class="cap">{slot("rail-cap")}</p></div>
  {table(["Episode", "VN-Index peak", "Trough", "Drawdown", "Back to peak", "Trigger"], ep_rows)}
  {lessons_html}
</section>

<section class="act" id="insights">
  <div class="act-head"><span class="kicker">Act II · Insights · 2025-2026</span><h2>{slot("act2-title")}</h2><p class="lede">{slot("act2-sub")}</p></div>
  {tiles(D["pulse"])}
  <div class="two">
    <div class="panel"><h3>{slot("chart-macro-title")}</h3><div class="chart"><canvas id="macroChart" aria-label="Credit growth and VN-Index"></canvas></div><p class="cap">{slot("chart-macro-cap")}</p></div>
    {f'<div class="panel"><h3>{slot("chart-sb-title")}</h3><div class="chart"><canvas id="sbChart" aria-label="Broker target error"></canvas></div><p class="cap">{slot("chart-sb-cap")}</p></div>' if show_sb else ''}
  </div>
  <div class="panel"><h3>{slot("matrix-title")}</h3>{table(["Theme"] + D["matrix_cols"], mx_rows)}<p class="cap">{slot("matrix-cap")}</p></div>
  {insights_html}
</section>

<section class="act" id="foresights">
  <div class="act-head"><span class="kicker">Act III · Foresights · 2026-2028</span><h2>{slot("act3-title")}</h2><p class="lede">{slot("act3-sub")}</p></div>
  <div class="panel"><h3>{slot("chart-views-title")}</h3><div class="chart tall"><canvas id="viewsChart" aria-label="House forecasts"></canvas></div><p class="cap">{slot("chart-views-cap")}</p></div>
  <div class="panel"><h3>{slot("lane-title")}</h3><div class="lane">{lane}</div></div>
  {foresights_html}
</section>

<section class="act" id="rulebook">
  <div class="act-head"><span class="kicker">Act IV · Agent rulebook</span><h2>{slot("act4-title")}</h2><p class="lede">{slot("act4-sub")}</p></div>
  <div class="filters" role="group" aria-label="Filter rules by layer"><button type="button" id="f-all" data-f="all" aria-pressed="true">All</button><button type="button" id="f-t0" data-f="T0" aria-pressed="false">T0 guardrail</button><button type="button" id="f-t2" data-f="T2" aria-pressed="false">T2 analyst</button><button type="button" id="f-t3" data-f="T3" aria-pressed="false">T3 PM / risk</button></div>
  {rulebook}
</section>

<section class="act" id="sources">
  <div class="act-head"><span class="kicker">Sources</span><h2>Where each number comes from</h2><p class="lede small">{slot("sources-note")}</p></div>
  <ol class="src"><!--SRC--></ol>
</section>
</div>
<script>
const D = {json.dumps(chart_data, ensure_ascii=False)};
""" + (HERE / "charts.js").read_text(encoding="utf-8") + "</script>\n"

page = page.replace("<!--SRC-->", src_list_fn())
unused = SRC_IDS - used
if unused:
    print("WARN sources never cited:", sorted(unused))
OUT.write_text(page, encoding="utf-8")
print("wrote", OUT, len(page), "bytes;", len(RULES), "rules;", len(used), "sources cited; scoreboard", show_sb)
