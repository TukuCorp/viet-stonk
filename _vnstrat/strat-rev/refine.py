"""Stage 1b refinement screen around round-1 winners (strat-rev).

Runs extra configs (mid-cap mom slice, mom+pullback hybrid, dd pullbacks,
OBV/updown with buffers/trend filters, Amihud weight variants) and merges
into screen_results.tsv. SCREENED only.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from screen import OUT, Screen  # noqa: E402


def configs2():
    cfgs = []
    def add(name, family, **kw):
        base = dict(mode="pullback", score_kind="ret10", trend="ma200", n_hold=20,
                    top_n=50, freq="M", buffer=0, fixed_slot=False, min_hist=120)
        base.update(kw); base["name"] = name; base["family"] = family; cfgs.append(base)
    KNIFE = dict(min_ret20=-0.35, min_ret5=-0.25, min_dd252=-0.45)
    # mid-cap momentum slice variants
    add("mid_mom90_n15", "d_midcap", mode="mom", mom_window=90, trend="none", slice_lo=14, n_hold=15, min_hist=70)
    add("mid_mom180_n15", "d_midcap", mode="mom", mom_window=180, trend="none", slice_lo=14, n_hold=15, min_hist=140)
    add("mid_mom252_n15", "d_midcap", mode="mom", mom_window=252, trend="none", slice_lo=14, n_hold=15, min_hist=200)
    add("mid_mom60_n15", "d_midcap", mode="mom", mom_window=60, trend="none", slice_lo=14, n_hold=15, min_hist=50)
    add("mid_mom126_n10", "d_midcap", mode="mom", mom_window=126, trend="none", slice_lo=14, n_hold=10)
    add("mid_mom126_n20", "d_midcap", mode="mom", mom_window=126, trend="none", slice_lo=14, n_hold=20)
    add("mid_mom126_n15_buf25", "d_midcap", mode="mom", mom_window=126, trend="none", slice_lo=14, n_hold=15, buffer=25)
    add("mid_mom126_n15_ma200", "d_midcap", mode="mom", mom_window=126, trend="ma200", slice_lo=14, n_hold=15)
    add("mid_mom126_n15_ma200_fixed", "d_midcap", mode="mom", mom_window=126, trend="ma200", slice_lo=14, n_hold=15, fixed_slot=True)
    add("mid_mom126_n20_ma100", "d_midcap", mode="mom", mom_window=126, trend="ma100", slice_lo=14, n_hold=20)
    add("slice10_mom126_n15", "d_midcap", mode="mom", mom_window=126, trend="none", slice_lo=9, n_hold=15)
    add("slice20_mom126_n15", "d_midcap", mode="mom", mom_window=126, trend="none", slice_lo=19, n_hold=15)
    add("mid_mom126_n15_excllu", "d_midcap", mode="mom", mom_window=126, trend="none", slice_lo=14, n_hold=15, excl_limitup=True)
    add("mid_mom126s5_n15", "d_midcap", mode="mom", mom_window=126, mom_skip=5, trend="none", slice_lo=14, n_hold=15)
    add("mom126_top50_n20_ctrl", "d_midcap", mode="mom", mom_window=126, trend="none", n_hold=20)
    add("mid_mom126_n15_wkly", "d_midcap", mode="mom", mom_window=126, trend="none", slice_lo=14, n_hold=15, freq="W")
    # mom + pullback hybrids
    add("mid_mompull70_n15", "a_pullback", mode="mom_pull", mom_w=0.7, trend="ma100", slice_lo=14, n_hold=15, **KNIFE)
    add("mid_mompull50_n15", "a_pullback", mode="mom_pull", mom_w=0.5, trend="ma100", slice_lo=14, n_hold=15, **KNIFE)
    add("top_mompull70_ma200_n20", "a_pullback", mode="mom_pull", mom_w=0.7, trend="ma200", n_hold=20)
    add("mid_mompull70vol_n15", "a_pullback", mode="mom_pull", mom_w=0.7, vol_w=0.25, trend="ma100", slice_lo=14, n_hold=15, **KNIFE)
    add("mid_mompull70_notrend_n15", "a_pullback", mode="mom_pull", mom_w=0.7, trend="none", slice_lo=14, n_hold=15)
    # Amihud weight variants
    add("mid_amihud30_mom_n15", "d_midcap", mode="amihud_mom", ami_w=0.3, trend="none", slice_lo=14, n_hold=15)
    add("mid_amihud70_mom_n15", "d_midcap", mode="amihud_mom", ami_w=0.7, trend="none", slice_lo=14, n_hold=15)
    add("mid_amihud_mom_n20", "d_midcap", mode="amihud_mom", ami_w=0.5, trend="none", slice_lo=14, n_hold=20)
    # volume refinements
    add("vol_obv_buf30_n20", "c_volume", mode="obv", trend="none", buffer=30)
    add("vol_obv_ma100_n20", "c_volume", mode="obv", trend="ma100")
    add("vol_updown_buf30_n20", "c_volume", mode="updown", trend="none", buffer=30)
    add("vol_obvmom60_buf30_n20", "c_volume", mode="obv_mom", trend="none", buffer=30)
    add("vol_obvmom60_ma100_n20", "c_volume", mode="obv_mom", trend="ma100")
    add("vol_obvmom60_n25", "c_volume", mode="obv_mom", trend="none", n_hold=25)
    # dd pullback refinements
    add("pb_dd252_ma200_n20", "a_pullback", score_kind="dd252", trend="ma200")
    add("pb_dd60_ma100_n20", "a_pullback", score_kind="dd60", trend="ma100")
    add("pb_dd60_ma200_n20_buf30", "a_pullback", score_kind="dd60", trend="ma200", buffer=30)
    add("pb_dd60_ma200_n20_knife", "a_pullback", score_kind="dd60", trend="ma200", **KNIFE)
    add("pb_dd60_mom126pos_n20", "a_pullback", score_kind="dd60", trend="mom126pos")
    # squeeze refinements around best squeeze
    add("sq_atrratio_ma100_n20", "e_squeeze", mode="squeeze", trend="ma100", sq_feat="atrratio10_60")
    add("sq_atrratio_buf30_n20", "e_squeeze", mode="squeeze", trend="ma200", sq_feat="atrratio10_60", buffer=30)
    return cfgs


def main():
    scr = Screen()
    rows = []
    for cfg in configs2():
        nav, to = scr.run_config(cfg)
        cagr, sharpe, mdd, turnover, worst, yrs, c1, c2 = scr.metrics(nav, to)
        rows.append({
            "name": cfg["name"], "family": cfg["family"],
            "params_json": json.dumps(cfg, sort_keys=True),
            "cagr": round(cagr, 6), "sharpe": round(sharpe, 4), "mdd": round(mdd, 6),
            "turnover": round(turnover, 4), "worst_year": round(worst, 6),
            "cagr_2016_2019": round(c1, 6), "cagr_2020_2024": round(c2, 6),
            "beats_market_9.73": cagr > 0.0973, "beats_funds_15.56": cagr > 0.1556,
            "label": "SCREENED",
            **{f"ret{y}": round(v, 4) for y, v in sorted(yrs.items())},
        })
        print(f"{cfg['name']:38s} CAGR {cagr*100:7.2f}% Sh {sharpe:5.2f} MDD {mdd*100:6.1f}% TO {turnover:4.2f}", flush=True)
    new = pd.DataFrame(rows)
    old = pd.read_csv(OUT, sep="\t") if OUT.is_file() else pd.DataFrame()
    all_df = pd.concat([old, new], ignore_index=True) if len(old) else new
    all_df = all_df.drop_duplicates(subset=["name"], keep="last").sort_values("cagr", ascending=False)
    all_df.to_csv(OUT, sep="\t", index=False, encoding="utf-8")
    print(f"\nmerged {OUT} rows={len(all_df)}")
    print(all_df.head(15)[["name", "family", "cagr", "sharpe", "mdd", "turnover"]].to_string(index=False))
    print("beats funds:", int(all_df["beats_funds_15.56"].sum()), " beats market:", int(all_df["beats_market_9.73"].sum()))


if __name__ == "__main__":
    main()
