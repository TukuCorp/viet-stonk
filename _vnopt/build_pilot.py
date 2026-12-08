import csv, pathlib

out = pathlib.Path(__file__).parent.parent / "vnopt-pilot.tsv"
header = ["id","label","url","date","pillar","annual_cost","evidence_metric","vn_fit_at_100_500m","score_0_10","verdict","rationale"]
rows = [
    ["strat_vndiamond_etf_trend","PARTIAL","https://dautu.dragoncapital.com.vn/product/etf/fuevfvnd","2026-12-07","Pillar1_Alpha",
     "0.80%/yr management fee plus 0.1% tax on each sale and broker fee per order (0.03% on DragonX)",
     "NAV 1y -23.47% and 3y +15.75% to 2026-12-07 vs VNDIAMOND Index -24.45% and +11.40%; no independent Vietnam trend-filter evidence found",
     "100-unit lot about VND 2.94m at NAV/CCQ 29352 VND so size fits VND 100m-500m; top 10 holdings 87.4% of NAV and iNAV premium risk need monitoring",
     "5.0","HYBRID",
     "Score 5.0 (edge 1, feasibility 2, cost/legal 2) as a small satellite only because the 0.80%/yr ETF returned +15.75% over 3 years vs E1VFVN30 +65.66% and no independent Vietnam trend-filter evidence capped the edge score at 1."],
    ["data_fiinpro_x","PARTIAL","https://fiingroup.vn/en/fiinpro-x.html","2026-12-08","Pillar2_DataExec",
     "VND 130,800,000/yr (VND 10,900,000 per ID per month for FiinPro-X platform)",
     "Official price VND 10,900,000/ID/month covering 3600+ companies and 15+ years history; no independent study found that the subscription improves net returns",
     "Cost equals 130.8% of a VND 100m account per year and 26.2% of VND 500m/yr so it fails the low-spend constraint and duplicates PIT data already built",
     "1.0","SKIP",
     "Score 1.0 (edge 1, feasibility 0, cost/legal 0) because VND 130,800,000/yr must be earned back on a VND 100m-500m account with no independent evidence of incremental net return."],
    ["bench_e1vfvn30_dca","VERIFIED","https://dautu.dragoncapital.com.vn/product/etf/e1vfvn30","2026-12-07","Pillar4_StopDCA",
     "0.65%/yr management fee plus smaller operating costs borne in NAV, 0.1% tax on sale and broker fee per order (0.03% on DragonX)",
     "NAV 1y -9.05% and 3y +65.66% to 2026-12-07 vs VN30 TRI -8.46% and +69.21%; YTD +11.46% at 2026-12-07",
     "100-unit lot about VND 3.17m at NAV/CCQ 31748 VND so monthly DCA fits VND 100m-500m with HOSE T+2 trading, 100-unit lots and low weekly effort",
     "7.0","BENCHMARK_ONLY",
     "Score 7.0 (edge 2, feasibility 3, cost/legal 2) as the prudent core benchmark because the 0.65%/yr management fee and +65.66% 3-year NAV return to 2026-12-07 give low-effort market exposure that prior quant baselines failed to beat."],
]
for r in rows:
    assert len(r) == len(header), r
    for f in r:
        assert "\t" not in f and "\n" not in f and "\r" not in f, f

if out.exists():
    existing = out.read_text(encoding="utf-8").strip().splitlines()
    done = {ln.split("\t")[0] for ln in existing[1:] if ln.strip()}
    rows = [r for r in rows if r[0] not in done]
    mode = "a"
    with out.open("a", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerows(rows)
else:
    with out.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
print(f"wrote {out} rows_added={len(rows)}")
