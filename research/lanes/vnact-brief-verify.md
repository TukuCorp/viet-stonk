# Brief vnact-verify: Independently verify the 25-row sample from `research/lanes/vnopt-sample.tsv`

Folder: `C:\Users\tukum\Downloads\viet-stonk`. Output file: `vnact-verify.md`. Throwaway files go in `_vnact/`. Today is 2026-12-08 (ICT, UTC+7).

Context: A 5-lane horde screen produced `research/lanes/vnopt-merged.tsv` (48 VN quant/portfolio options) and a 25-row verification sample `research/lanes/vnopt-sample.tsv`. You are the independent verifier lane. Two other parallel lanes (`vnact-c3test` and `vnact-core`) are running C3 IS backtests and building the core-satellite blueprint; stay strictly on verifying `research/lanes/vnopt-sample.tsv`.

Out of scope: do NOT edit `src/`, `tests/`, `trials.tsv`, `research/lanes/vnopt-merged.tsv`, or any other lane's files.

## Task
1. Read `research/lanes/vnopt-sample.tsv` (25 rows).
2. For each of the 25 rows, re-open its cited `url` (using `webfetch` or a Python script / `websearch` if a PDF or JS page blocks direct fetch) and check:
   - Does the URL load / exist and actually support the `annual_cost` and `evidence_metric` numbers claimed?
   - Is the `label` (`VERIFIED`, `PARTIAL`, `CLAIMED`) accurate, or should it be downgraded?
   - Are there any invented numbers, wrong dates, or misread returns/fees?
3. Write `vnact-verify.md` with:
   - Summary scorecard: `CONFIRMED`, `DOWNGRADE_LABEL`, `CORRECTION_NEEDED`, `UNREACHABLE` counts out of 25.
   - Full 25-row verification table (`id`, `original_label`, `verified_status`, `checked_url`, `finding`).
   - Top corrections that materially change the decision menu (especially for top-ranked `PURSUE`/`HYBRID` rows: `strat_ep_quality_c3`, `exec_tcbs_iflash_zero`, `bench_fuemav30_kiv30`, `strat_earnings_surprise_pead`, `bench_veof_dca`, `bench_e1vfvn30_dca`).

## Hard rules
1. Do not paste raw HTML/JSON into terminal or files.
2. Search budget: max 2 fetches/searches per row; if a site blocks automated fetch (403/Cloudflare/PDF), mark `UNREACHABLE` honestly — never guess.
3. UTF-8 for all files. Avoid dollar signs in shell text.

## Done when
All 25 rows from `research/lanes/vnopt-sample.tsv` appear in `vnact-verify.md` with an explicit status and concise finding.

## Last action (mandatory)
As your very last action, run:
```powershell
hc send t1bh "vnact-verify finished: 25 rows audited, file vnact-verify.md"
```
