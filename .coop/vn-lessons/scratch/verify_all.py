import csv, json, re, datetime
from pathlib import Path

ROOT = Path("C:/Users/tukum/Downloads/viet-stonk")
D = json.loads((ROOT / "_vnlessons/data.json").read_text(encoding="utf-8"))
H = (ROOT / ".lavish/2026-11-28-vietnam-lessons.html").read_text(encoding="utf-8")
COPY = (ROOT / "_vnlessons/copy.md").read_text(encoding="utf-8")

print("=== 1. HTML STRUCTURAL CHECK ===")
fns = sorted(set(int(x) for x in re.findall(r'href="#s(\d+)"', H)))
lis = sorted(set(int(x) for x in re.findall(r'id="s(\d+)"', H)))
missing = sorted(set(fns) - set(lis))
unused = sorted(set(lis) - set(fns))
local_links = re.findall(r'href="[^"]*(\.lavish/|vnlessons-|vnalpha-)', H)
sections = re.findall(r'<section[^>]*id="([^"]+)"', H)
canvases = re.findall(r'<canvas[^>]*id="([^"]+)"', H)
svgs = re.findall(r'<svg\b', H)
rules_if_then = re.findall(r'<div class="rule">.*?</div>', H, re.S)
bad_rules = [r for r in rules_if_then if "IF " not in r or " THEN " not in r]
print(f"sections ({len(sections)}): {sections}")
print(f"canvases ({len(canvases)}): {canvases}")
print(f"svgs: {len(svgs)}")
print(f"footnotes cited: {len(fns)}, sources rendered: {len(lis)}")
print(f"missing targets: {missing}")
print(f"unused sources in HTML <ol>: {len(unused)} -> {unused}")
print(f"local/self links: {local_links}")
print(f"rule cards: {len(rules_if_then)}, missing IF..THEN: {len(bad_rules)}")

print("\n=== 2. WORD COUNT CAPS (copy.md) ===")
slots = {}
for m in re.finditer(r"^## (\S+)\n(.*?)(?=^## |\Z)", COPY, re.S | re.M):
    slots[m.group(1)] = m.group(2).strip()
for k, v in slots.items():
    if k.endswith("-cap"):
        wc = len(v.split())
        if wc > 35:
            print(f"WARN cap >35 words: {k} ({wc}w): {v}")
    elif re.match(r"^(lesson|insight|foresight)-\d+$", k):
        m = re.search(r"^body:\s*(.+)$", v, re.M)
        if m:
            wc = len(m.group(1).split())
            if wc > 55:
                print(f"WARN card body >55 words: {k} ({wc}w)")
print("word-cap scan done.")

print("\n=== 3. RECOMPUTE DRAWDOWNS & RECOVERY MONTHS ===")
def parse_d(s):
    for fmt in ("%d %b %Y", "%b %Y"):
        try:
            return datetime.datetime.strptime(s, fmt)
        except ValueError:
            pass
    return None

for e in D["episodes"]:
    calc_dd = round((e["trough"] - e["peak"]) / e["peak"] * 100, 1)
    shown_dd = e.get("dd", calc_dd)
    pd = parse_d(e["peak_date"])
    td = parse_d(e["trough_date"])
    rd = parse_d(e.get("recover", ""))
    calc_ttt = round((td - pd).days / 30.4375, 1) if pd and td else None
    calc_rec_trough = round((rd - td).days / 30.4375, 1) if rd and td else None
    calc_rec_peak = round((rd - pd).days / 30.4375, 1) if rd and pd else None
    print(f"{e['short']}: peak={e['peak']} ({e['peak_date']}) trough={e['trough']} ({e['trough_date']}) | "
          f"dd calc={calc_dd}% json={shown_dd}% diff={round(shown_dd-calc_dd,2)} | "
          f"ttt json={e.get('months_to_trough')} calc={calc_ttt} | "
          f"rec json={e.get('recover_m')} calc(trough->rec)={calc_rec_trough} calc(peak->rec)={calc_rec_peak}")

print("\n=== 4. RECOMPUTE BROKER SCOREBOARD & 2025 AVG MISS ===")
errs_2025 = []
for r in D["scoreboard"]:
    calc = round((r["target"] - r["actual"]) / r["actual"] * 100, 1)
    if r["year"] == 2025:
        errs_2025.append((r["target"] - r["actual"]) / r["actual"] * 100)
    print(f"{r['year']} {r['desk']}: target={r['target']} actual={r['actual']} err={calc}%")
avg_2025 = sum(errs_2025) / len(errs_2025)
print(f"2025 avg miss (exact): {avg_2025:.2f}% (tile shows: {D['tiles'][2]['value']})")

print("\n=== 5. RECOMPUTE 2027 UPSIDE FROM 1653.90 ===")
close = 1653.90
for v in D["views"]:
    up_base = (v["base"] / close - 1) * 100
    up_low = (v["low"] / close - 1) * 100
    up_high = (v["high"] / close - 1) * 100
    print(f"{v['who']} ({v['date']}): low={v['low']} base={v['base']} high={v['high']} | upside={up_base:.1f}% (range {up_low:.1f}%..{up_high:.1f}%)")

print("\n=== 6. URL CHECK CSV ===")
uc_path = ROOT / "_vnlessons/url_check.csv"
if uc_path.exists():
    rows = list(csv.DictReader(uc_path.open(encoding="utf-8")))
    print(f"url_check.csv rows: {len(rows)}, cols: {list(rows[0].keys()) if rows else []}")
    from collections import Counter
    if rows:
        for col in ("status", "label", "ok", "http", "result"):
            if col in rows[0]:
                print(f"  {col}:", Counter(r[col] for r in rows))
    cited_urls = {s["id"]: s["url"] for s in D["sources"] if s["id"] in fns}
    uc_urls = {r.get("url") for r in rows}
    missing_uc = [sid for sid, u in cited_urls.items() if u not in uc_urls]
    print(f"cited sources not in url_check.csv: {missing_uc}")
else:
    print("url_check.csv NOT FOUND")
