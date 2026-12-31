import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "research/lanes/vnopt-s05.tsv"
HEADER = ["id", "label", "url", "date", "pillar", "annual_cost", "evidence_metric",
          "vn_fit_at_100_500m", "score_0_10", "verdict", "rationale"]

ROWS = [
    ["bench_fuemav30_kiv30", "VERIFIED",
     "https://koreainvestment.com.vn/storage/etf-fund-docs/factsheet/202606/1784009146_6a55d1baccc006.59003372.pdf",
     "2026-06", "Pillar4_StopDCA",
     "FUEKIV30 management 0.55%/yr; FUEMAV30 management 0.6%/yr (both deducted in NAV)",
     "KIM Jun2026 factsheet: FUEKIV30 NAV VND2597.6bn and fee 0.55%/yr; Mirae Asset factsheet: FUEMAV30 fee 0.6%/yr; both track VN30 like E1VFVN30",
     "HOSE-listed ETFs in 100-share lots (T+2 settlement for shares); fits VND100-500m DCA with no fund subscription step; check on-exchange spread vs NAV before switching the core",
     "7.0", "PURSUE",
     "Same VN30 exposure as E1VFVN30 for 0.55-0.6%/yr instead of about 0.65%/yr saves roughly VND100k-500k a year per VND100-500m invested, so prefer FUEKIV30 as the drop-in ETF core leg."],
    ["bench_veof_dca", "VERIFIED",
     "https://vinacapital.com/en/investment-solutions/onshore-funds/veof/",
     "2026-12-08", "Pillar4_StopDCA",
     "Management 1.75%/yr in NAV; subscription 0%; redemption 2% in year 1, 1% in year 2, 0% from day 730",
     "Calendar returns vs VN-Index: 2025 +13.6% vs +40.9%; 2024 +24.4% vs +12.1%; inception 01/07/2014",
     "Minimum VND100,000, daily dealing Mon-Fri via MiO; ideal DCA mechanics at VND100-500m if each tranche is held at least 2 years to avoid redemption fees",
     "6.5", "HYBRID",
     "VEOF beat the VN-Index in 2024 (+24.4% vs +12.1%) but lagged heavily in 2025 (+13.6% vs +40.9%), so keep it as the active leg of the E1VFVN30+VEOF blend rather than the sole core."],
    ["bench_vesaf_dca", "VERIFIED",
     "https://vinacapital.com/en/investment-solutions/onshore-funds/vesaf/",
     "2026-12-08", "Pillar4_StopDCA",
     "Management 1.75%/yr in NAV; subscription 0%; redemption 2% in year 1, 1% in year 2, 0% from day 730",
     "Calendar returns vs VN-Index: 2025 +6.3% vs +40.9%; 2024 +22.1% vs +12.1%; 2021 +67.0% vs +35.7%; inception 18/04/2017",
     "Minimum VND100,000, daily dealing; small/mid-cap tilt brings higher volatility, so size it as a satellite within a VND100-500m portfolio",
     "6.0", "HYBRID",
     "VESAF returned only +6.3% in 2025 vs VN-Index +40.9% after strong 2021 (+67.0%) and 2024 (+22.1%) gains, so use it as a volatile small/mid-cap satellite, not a core replacement."],
    ["bench_vmeef_dca", "VERIFIED",
     "https://vinacapital.com/en/investment-solutions/onshore-funds/vmeef",
     "2026-12-08", "Pillar4_StopDCA",
     "Management 1.75%/yr in NAV; subscription 0%; redemption 2% in year 1, 1% in year 2, 0% from day 730",
     "Calendar returns vs VN-Index: 2025 +7.4% vs +40.9%; 2024 +34.0% vs +12.1%; inception 04/05/2023 with no 2022 bear-market record",
     "Minimum VND100,000, daily dealing; mechanics fit VND100-500m DCA but the live record is only about 2.5 years",
     "5.5", "BENCHMARK_ONLY",
     "VMEEF has no 2022 bear-test record (inception May 2023) and lagged in 2025 (+7.4% vs VN-Index +40.9%), so treat it as a monitored benchmark option, not a DCA core."],
    ["bench_dcds_dca", "PARTIAL",
     "https://dragoncapitalprod.blob.core.windows.net/cms1public/DCDS-202601-VN.pdf",
     "2026-01", "Pillar4_StopDCA",
     "Management fee up to 2%/yr; 12-month expense ratio 2.1% (Jul2025 factsheet)",
     "Annual returns vs VN-Index: 2025 +32.9% vs +40.9%; 2024 +23.9% vs +12.1%; 2023 +27.5% vs +12.2%; fund operating since 2004",
     "Open-ended dealing via Dragon Capital and distributors; amounts fit VND100-500m but a 2.1% expense ratio costs VND2.1m-10.5m a year at that scale",
     "5.5", "HYBRID",
     "DCDS has the longest record here (since 2004) and beat the index in 2024 (+23.9% vs +12.1%), but its 2.1% expense ratio is the highest in this shard, so satellite use only."],
    ["bench_ssisca_dca", "PARTIAL",
     "https://ssi.com.vn/en/individual-customer/sca-performance",
     "2026-11-23", "Pillar4_StopDCA",
     "Management fee 1.75%/yr in NAV per prospectus; SSI SIP subscription free from VND10000 per SSIAM",
     "Fund delivered +11.99% in 2025 (2025 AGM report) vs VN-Index +40.9% in 2025; inception 26/09/2014",
     "Daily NAV with SIP from VND10000 via SSI; fits VND100-500m DCA; quality-compounder style lags rallies led by index heavyweights outside its holdings",
     "6.0", "HYBRID",
     "SSI-SCA made only +11.99% in 2025 vs VN-Index +40.9% despite a since-2014 record, so it diversifies style as a satellite rather than replacing the VEOF core."],
    ["bench_vcbf_bcf", "VERIFIED",
     "https://vcbf.com/images/2026/vcbf_blue_chip_fund_vcbf-bcf_122025_.pdf",
     "2025-12", "Pillar4_StopDCA",
     "Management 1.9%/yr for both BCF and MGF in NAV; subscription 0%; BCF redemption 2% within 12 months, 0% after 12 months",
     "BCF Dec2025: YTD +22.84% vs VN100 +44.24% and 3-year 22.11%/yr vs 25.68%/yr; MGF Dec2025: 3-year 21.05%/yr vs VNMIDCAP 19.22%/yr",
     "Both fit VND100-500m amounts; BCF is large-cap vs VN100 and MGF is mid-cap (inception Dec2021) - check the MGF dealing calendar, which VCBF materials have listed as Tue/Thu only",
     "5.0", "HYBRID",
     "BCF lagged VN100 in 2025 (+22.84% vs +44.24% YTD to Dec2025) at a 1.9%/yr fee, so only MGF (3-year +21.05%/yr vs 19.22%/yr for its index) merits a hybrid satellite role."],
    ["bench_vn_term_deposit", "VERIFIED",
     "https://vnexpress.net/big-4-ngan-hang-nhap-cuoc-dua-tang-lai-suat-tiet-kiem-4994602.html",
     "2025-12-17", "Pillar4_StopDCA",
     "No fund fee; 12-month deposit interest 5.2%/yr at state-bank counters in Dec2025 rising to about 6.8%/yr online at big banks by Dec2026 press reports, with many private banks above 6%/yr",
     "VnExpress 17/12/2025: Vietcombank/BIDV/VietinBank/Agribank 12m at counter 5.2%/yr and online 4.7-5.3%/yr, many banks above 6%/yr for 12m; VN-Index gained +40.9% in 2025",
     "Any amount including VND100-500m with zero weekly effort by rolling 12-month terms; best used as a cash sleeve and hurdle rate - spread large sums across banks to respect deposit-insurance limits",
     "6.5", "BENCHMARK_ONLY",
     "At roughly 5.2-6.8%/yr for 12 months a term deposit is a capital-preservation hurdle and cash sleeve, not an equity replacement after the VN-Index gained +40.9% in 2025."],
    ["bench_offshore_vn_etf", "PARTIAL",
     "https://www.veil.uk/the-fund/",
     "2026-12-08", "Pillar4_StopDCA",
     "VNM net expense 0.66%/yr; XFVT ongoing charge 0.85%/yr; VEIL management fee flat 1.50%/yr - before FX conversion, offshore brokerage and custody costs",
     "VanEck Dec2026: VNM net assets about USD416m with net expense 0.66%/yr; VEIL official site: LSE-listed since 11/08/1995 with flat management fee 1.50%/yr",
     "Poor fit for a VN-resident VND100-500m account: needs an offshore broker, FX conversion/registration for outbound investment (Circular 34/2026/TT-NHNN), foreign-currency dealing and overseas tax reporting, so fixed friction swamps any fee saving vs onshore ETFs",
     "3.0", "SKIP",
     "Offshore Vietnam wrappers already charge 0.66-1.50%/yr before the FX, brokerage and compliance friction that dominates at VND100-500m, so skip them against onshore E1VFVN30 and VEOF."],
]

for row in ROWS:
    assert len(row) == len(HEADER), row[0]
    for field in row:
        assert "\t" not in field and "\n" not in field, row[0]

existing_ids = set()
if OUT.exists():
    lines = OUT.read_text(encoding="utf-8").splitlines()
    for line in lines[1:]:
        if line.strip():
            existing_ids.add(line.split("\t")[0])
else:
    OUT.write_text("\t".join(HEADER) + "\n", encoding="utf-8")

with OUT.open("a", encoding="utf-8", newline="") as f:
    for row in ROWS:
        if row[0] in existing_ids:
            continue
        f.write("\t".join(row) + "\n")
        print("appended", row[0])

print("done, existing skipped:", sorted(existing_ids))
