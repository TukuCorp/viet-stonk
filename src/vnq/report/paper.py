"""The public page of the 12-month paper run: index numbers against the ETF, never a holding.

Pure function of the recorded run and its weekly rows (`vnq.climb.forward`). Only the fields
named here reach the page, and anything that looks like a stock code stops it.
"""

import json
import re
from datetime import date
from typing import Any

WEEKS = 52
FALL_ALERT = 0.25  # the default of `vnq paper health`
SOURCES = {
    "market": "The whole market", "momentum": "Past-year winners", "small": "Thinly traded stocks",
    "calm": "Calm stocks", "other": "Everything else",
}
_CODE = re.compile(r"(?<![A-Za-z0-9])(?:[A-Z][A-Z0-9]{2}|[A-Z][A-Z0-9]{5,7})(?![A-Za-z0-9])")
_NOT_A_CODE = {"ETF", "HNX", "VNINDEX", "E1VFVN30"}
_CLOCK = re.compile(r"T\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-]\d\d:\d\d)?")

CSS = """
:root{color-scheme:light dark;--bg:light-dark(#fff,#0e1116);--ink:light-dark(#111317,#edf0f5);
--mute:light-dark(#525866,#9aa3b2);--rule:light-dark(#dde1e8,#2a313d);--soft:light-dark(#f1f4f8,#171c24);
--us:light-dark(#2a5bd7,#338ced);--etf:light-dark(#0b6b46,#2fa574)}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:860px;margin:0 auto;padding:24px 18px 40px}
h1{font-size:clamp(27px,5vw,42px);line-height:1.12;letter-spacing:-.02em;margin:10px 0 8px;text-wrap:balance}
h2{font-size:19px;margin:36px 0 8px}
p{margin:0 0 10px;max-width:64ch}
.mute{color:var(--mute);font-size:14px}
.flag{display:inline-block;background:var(--soft);font-size:14px;font-weight:600;padding:5px 10px}
.tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:0 20px;margin:22px 0 0;border-top:1px solid var(--rule);border-bottom:1px solid var(--rule)}
.tile{padding:12px 0}
.tile b{display:block;font-size:26px;line-height:1.2;font-variant-numeric:tabular-nums}
.key{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:6px;background:var(--c)}
.us{--c:var(--us)}.etf{--c:var(--etf)}
.plot{position:relative;height:270px;margin:14px 104px 30px 38px;touch-action:pan-y}
.plot svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.plot path{fill:none;stroke:var(--c);stroke-width:2;vector-effect:non-scaling-stroke;stroke-linejoin:round}
.grid{position:absolute;left:0;right:0;border-top:1px solid var(--rule)}
.grid.base{border-top:1px dashed var(--mute)}
.grid span{position:absolute;right:100%;top:-9px;padding-right:8px;font-size:12px;line-height:18px;color:var(--mute)}
.when{position:absolute;top:100%;margin-top:8px;font-size:12px;color:var(--mute);white-space:nowrap;transform:translateX(-50%)}
.when.first{transform:none}.when.last{transform:translateX(-100%)}
.end{position:absolute;left:100%;margin:-10px 0 0 10px;font-size:13px;line-height:20px;white-space:nowrap}
.none{position:absolute;inset:0;display:grid;place-items:center;color:var(--mute)}
.cross{position:absolute;top:0;bottom:0;border-left:1px solid var(--mute);display:none}
.tip{position:absolute;top:4px;background:var(--bg);border:1px solid var(--rule);padding:6px 9px;font-size:13px;line-height:1.45;white-space:nowrap;display:none}
.bar{display:grid;grid-template-columns:11em 1fr 3.6em;gap:10px;align-items:center;padding:5px 0;font-size:15px}
.bar i{position:relative;height:16px;display:block}
.bar i::before{content:"";position:absolute;left:var(--z);top:-5px;bottom:-5px;border-left:1px solid var(--mute)}
.bar i::after{content:"";position:absolute;left:var(--l);width:var(--w);top:0;bottom:0;background:var(--us);border-radius:3px}
.bar span:last-child{text-align:right;font-variant-numeric:tabular-nums}
.rule{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.rule div{background:var(--soft);padding:14px 16px}
.rule b{display:block}
details{margin-top:6px}summary{cursor:pointer;padding:8px 0;font-size:14px}
.scroll{max-height:340px;overflow:auto}
table{border-collapse:collapse;width:100%;font-size:14px;font-variant-numeric:tabular-nums}
th,td{text-align:right;padding:6px 8px;border-bottom:1px solid var(--rule)}th:first-child,td:first-child{text-align:left}
@media(max-width:600px){.tiles{grid-template-columns:1fr 1fr}.tile+.tile+.tile{border-top:1px solid var(--rule)}
.plot{height:230px;margin-right:92px}.bar{grid-template-columns:8.6em 1fr 3.2em;gap:8px;font-size:14px}.rule{grid-template-columns:1fr}}
"""

# Points come from the page's own data; the script only moves a line and fills a label.
JS = """
const plot=document.querySelector(".plot"),pts=JSON.parse(document.getElementById("points").textContent);
const cross=plot.querySelector(".cross"),tip=plot.querySelector(".tip");
plot.addEventListener("pointermove",e=>{
  const box=plot.getBoundingClientRect(),x=100*(e.clientX-box.left)/box.width;
  const p=pts.reduce((a,b)=>Math.abs(b.x-x)<Math.abs(a.x-x)?b:a);
  cross.style.left=p.x+"%";cross.style.display=tip.style.display="block";tip.innerText=p.text;
  const at=p.x*box.width/100;
  tip.style.left=Math.max(0,at+10+tip.offsetWidth>box.width?at-10-tip.offsetWidth:at+10)+"px";
});
plot.addEventListener("pointerleave",()=>{cross.style.display=tip.style.display="none"});
"""


def refuse_codes(text: str) -> None:
    """ValueError when `text` holds anything that looks like a stock code."""
    found = sorted({m for m in _CODE.findall(_CLOCK.sub("", text)) if m not in _NOT_A_CODE})
    if found:
        raise ValueError(f"the paper page may not name a stock, found: {', '.join(found)}")


def _day(iso: str) -> str:
    on = date.fromisoformat(iso)
    return f"{on.day} {on:%b %Y}"


def _headline(run: dict[str, Any] | None, rows: list[dict[str, Any]], weeks: int) -> str:
    if run is None:
        return "The paper run has not started"
    if not rows:
        return "No week recorded yet"
    gap = round(rows[-1]["strategy"] - rows[-1]["etf"], 1)
    where = "Level with the ETF" if gap == 0 else f"{abs(gap):.1f} points {'ahead of' if gap > 0 else 'behind'} the ETF"
    return f"{where} after {weeks} week{'' if weeks == 1 else 's'}"


def _chart(run: dict[str, Any], rows: list[dict[str, Any]]) -> str:
    first, last = date.fromisoformat(run["start"]), date.fromisoformat(run["end"])
    span = (last - first).days
    points = [(0.0, 100.0, 100.0)]
    points += [(100 * (date.fromisoformat(r["as_of"]) - first).days / span, r["strategy"], r["etf"]) for r in rows]
    values = [v for _, *pair in points for v in pair]
    low, high = min(values), max(values)
    step = next((s for s in (1, 2, 5, 10, 20, 50) if (high - low) / s <= 4), 100)
    floor, top = int(low // step) * step, -int(-high // step) * step
    if floor == top:
        floor, top = floor - step, top + step

    def y(value: float) -> float:
        return 100 * (top - value) / (top - floor)

    out = [
        f'<div class="grid{" base" if tick == 100 else ""}" style="top:{y(tick):.2f}%"><span>{tick}</span></div>'
        for tick in range(floor, top + 1, step)
    ]
    middle = date.fromordinal((first.toordinal() + last.toordinal()) // 2)
    out += [f'<span class="when{c}" style="left:{at}%">{on:%b %Y}</span>'
            for c, at, on in ((" first", 0, first), ("", 50, middle), (" last", 100, last))]
    if not rows:
        return f'<div class="plot">{"".join(out)}<div class="none">Weekly results will appear here</div></div>'
    out.append('<svg viewBox="0 0 100 100" preserveAspectRatio="none" role="img" '
               'aria-label="Agent #37 and the ETF, both from 100. The table below has every week.">')
    for name, k in (("etf", 2), ("us", 1)):
        line = " L".join(f"{p[0]:.2f} {y(p[k]):.2f}" for p in points)
        out.append(f'<path class="{name}" d="M{line}"/>')
    out.append("</svg>")
    ends = [y(points[-1][1]), y(points[-1][2])]
    short = 9 - abs(ends[0] - ends[1])  # labels need 9% of the height each
    if short > 0:
        up = 0 if ends[0] <= ends[1] else 1
        ends[up] -= short / 2
        ends[1 - up] += short / 2
    x = points[-1][0]
    out += [f'<span class="end {c}" style="left:{x:.2f}%;top:{at:.2f}%"><i class="key"></i>{name} {value:.1f}</span>'
            for c, name, value, at in (("us", "Agent", rows[-1]["strategy"], ends[0]), ("etf", "ETF", rows[-1]["etf"], ends[1]))]
    data = [{"x": round(p[0], 2), "text": f"{_day(r['as_of'])}\nAgent {p[1]:.1f}\nETF {p[2]:.1f}"}
            for p, r in zip(points[1:], rows, strict=True)]
    out.append('<div class="cross"></div><div class="tip"></div></div>')
    return (f'<div class="plot">{"".join(out)}'
            f'<script type="application/json" id="points">{json.dumps(data)}</script><script>{JS}</script>')


def _sources(rows: list[dict[str, Any]]) -> str:
    split = rows[-1]["exposure"] if rows else None
    if split is None:
        return '<p class="mute">Shown once there are about three months of daily returns.</p>'
    points = {name: float(split["points"][name]) for name in SOURCES}
    low, high = min(0.0, *points.values()), max(0.0, *points.values())
    width = (high - low) or 1.0
    bars = "".join(
        f'<div class="bar"><span>{SOURCES[name]}</span><i style="--z:{100 * -low / width:.1f}%;'
        f'--l:{100 * (min(0.0, v) - low) / width:.1f}%;--w:{100 * abs(v) / width:.1f}%"></i><span>{v:+.1f}</span></div>'
        for name, v in points.items()
    )
    return (f'{bars}<p class="mute">Percentage points of daily return added up, without compounding. The first four are '
            f'plain bets anyone can make; they explain {split["fit"]:.0%} of the daily moves. '
            "Everything else is skill, luck, costs and timing.</p>")


def _table(rows: list[dict[str, Any]]) -> str:
    if not rows:
        return ""
    lines = "".join(
        f"<tr><td>{_day(r['as_of'])}</td><td>{r['strategy']:.1f}</td><td>{r['etf']:.1f}</td>"
        f"<td>{r['strategy'] - r['etf']:+.1f}</td></tr>" for r in reversed(rows)
    )
    return ("<details><summary>Every week as a table</summary><div class=\"scroll\"><table><tr><th>Week to</th>"
            f"<th>Agent</th><th>ETF</th><th>Gap</th></tr>{lines}</table></div></details>")


def render(run: dict[str, Any] | None, rows: list[dict[str, Any]]) -> str:
    """The whole page. `run` None means nothing has started; ValueError if a stock code turns up."""
    refuse_codes(json.dumps([run, rows]))
    weeks = min(WEEKS, len({date.fromisoformat(r["as_of"]).isocalendar()[:2] for r in rows}))
    newest = rows[-1] if rows else None
    flag = "Rehearsal on past dates, not a result" if run and run["dry_run"] else "Unproven. Paper money only."
    tiles = [
        ("Weeks done", f"{weeks} of {WEEKS}"),
        ('<i class="key us"></i>Agent #37', f"{newest['strategy']:.1f}" if newest else "-"),
        ('<i class="key etf"></i>VN30 ETF', f"{newest['etf']:.1f}" if newest else "-"),
        ("Agent's worst fall", f"{newest['drawdown']:.1%}" if newest else "-"),
    ]
    dates = f"{_day(run['start'])} to {_day(run['end'])}. " if run else ""
    verdict = f"on {_day(run['end'])}" if run else "after 12 months"
    parts = [
        f'<span class="flag">{flag}</span><h1>{_headline(run, rows, weeks)}</h1>',
        f"<p>{dates}One frozen set of trading rules, agent #37, runs for 12 months against a fund that tracks "
        "30 of Vietnam's largest and most traded stocks. Both start at 100, after trading costs.</p>",
        '<div class="tiles">' + "".join(f'<div class="tile"><span class="mute">{k}</span><b>{v}</b></div>' for k, v in tiles) + "</div>",
        ("<h2>Week by week</h2>" + _chart(run, rows) + _table(rows)) if run else "",
        "<h2>Where the agent's return came from</h2>" + _sources(rows),
        f"<h2>When it stops</h2><p>The answer comes {verdict}, not before.</p>"
        '<div class="rule"><div><b>Behind the ETF</b>Stop, and hold the ETF instead.</div>'
        "<div><b>Ahead of the ETF</b>Review it before any small real money.</div></div>"
        f'<p class="mute" style="margin-top:10px">A fall of more than {FALL_ALERT:.0%} raises an alert at any time.</p>',
        '<p class="mute" style="margin-top:36px">This page never shows what the agent holds. It is a study, not investment advice. '
        '<a href="https://github.com/TukuCorp/viet-stonk" style="color:inherit">Code and method</a></p>',
    ]
    body = "\n".join(p for p in parts if p)
    refuse_codes(re.sub(r"<style>.*?</style>|<script.*?</script>|<[^>]+>", " ", body, flags=re.S))
    return (
        '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
        f"<title>Paper run: agent #37 against the VN30 ETF</title>\n<style>{CSS}</style>\n</head>\n"
        f"<body><main>\n{body}\n</main></body>\n</html>\n"
    )
