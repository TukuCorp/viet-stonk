"""Screened summary tables for the report (from screen_results.tsv)."""
import pandas as pd
from pathlib import Path

HERE = Path(__file__).resolve().parent
d = pd.read_csv(HERE / "screen_results.tsv", sep="\t")
d = d[d["name"] != "VNINDEX_ref"].copy()
out = []
out.append(f"screened configs (excl VNINDEX ref): {len(d)}")
out.append(f"beats market 9.73%: {int((d.cagr>0.0973).sum())}, beats funds 15.56%: {int((d.cagr>0.1556).sum())}")
out.append("")
out.append("TOP 20 SCREENED")
out.append(d.head(20)[["name", "cagr", "sharpe", "mdd", "turnover"]].to_string(index=False))
out.append("")
# family medians by first token
d["fam"] = d["name"].str.split("_").str[0]
g = d.groupby("fam")["cagr"].agg(["count", "median", "max"]).sort_values("max", ascending=False)
out.append("FAMILY MEDIAN/MAX CAGR")
out.append(g.to_string())
out.append("")
pairs = [
    ("mom126_n12", "mom126_n12_nosplit", "A: split filter (n12 matched)"),
    ("mom126_n12_nosplit", "mom126_n10_nosplit_dd50", "A: n10 + dd50 (candidate A vs n12 nosplit)"),
    ("mom126_n20", "mom126_n12_nosplit", "nosplit n12 vs broad n20 plain"),
    ("comp4_n12", "comp4_n12_nosplit", "split filter on comp4"),
    ("comp4_n12", "comp4_n12_ma150bin", "regime gate on comp4"),
    ("compmom_n12", "compmom_n12_tier", "tier throttle on compmom (candidate B)"),
    ("compmom_n12_nosplit", "compmom_n12_nosplit_tier", "tier on compmom nosplit"),
    ("mom126_n12", "compmom_n12", "composite vs single mom126"),
    ("mom126_n12", "comp4_n12", "comp4 vs single mom126"),
    ("coresat_dyn", "coresat_dyn_nosplit_tierfix", "core-sat nosplit (candidate C)"),
    ("comp4_n12_nosplit", "comp4_n12_nosplit_exit50", "monthly exit filter on nosplit comp4"),
    ("ens_triple", "ens_triple_nosplit", "ensemble + nosplit"),
]
idx = d.set_index("name")
out.append("ABLATION PAIRS (SCREENED)")
for a, b, label in pairs:
    if a in idx.index and b in idx.index:
        ra, rb = idx.loc[a], idx.loc[b]
        out.append(f"{label}: {a} {ra.cagr*100:.2f}% -> {b} {rb.cagr*100:.2f}% (delta {(rb.cagr-ra.cagr)*100:+.2f}pp, Sharpe {ra.sharpe:.2f}->{rb.sharpe:.2f}, MDD {ra.mdd*100:.1f}%->{rb.mdd*100:.1f}%)")
    else:
        out.append(f"{label}: MISSING {a} or {b}")
out.append("")
neigh = ["mom126_n8_nosplit", "mom126_n9_nosplit", "mom126_n10_nosplit", "mom126_n11_nosplit",
         "mom126_n12_nosplit", "mom126_n15_nosplit", "mom126_n20_nosplit",
         "mom63_n10_nosplit", "mom84_n10_nosplit", "mom126_n10_nosplit_dd50",
         "mom168_n10_nosplit", "mom252_n12_nosplit", "mom126_n10_nosplit_invvol",
         "mom126_n10_nosplit_exit100dd15", "mom126_n10_nosplit_buf20",
         "mom126_n10_nosplit_tier", "mom126_n10_nosplit_dd50", "mom126_n12_nosplit_dd50"]
out.append("NEIGHBORHOOD A (SCREENED)")
for n in dict.fromkeys(neigh):
    if n in idx.index:
        r = idx.loc[n]
        out.append(f"{n}: cagr {r.cagr*100:.2f}% sharpe {r.sharpe:.2f} mdd {r.mdd*100:.1f}% to {r.turnover:.2f}")
out.append("")
neighb = ["compmom_n12", "compmom_n12_tier", "compmom_n10_tier", "compmom_n12_nosplit",
          "compmom_n12_nosplit_tier", "compmom_n12_nosplit_ma150bin", "comp4_n12_tier"]
out.append("NEIGHBORHOOD B (SCREENED)")
for n in neighb:
    if n in idx.index:
        r = idx.loc[n]
        out.append(f"{n}: cagr {r.cagr*100:.2f}% sharpe {r.sharpe:.2f} mdd {r.mdd*100:.1f}% to {r.turnover:.2f}")
text = "\n".join(out)
(HERE / "tables_screen.md.txt").write_text(text, encoding="utf-8")
print(text)
