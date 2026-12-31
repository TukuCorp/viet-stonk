# Brief vnopt-s01: Evaluate VN quant / portfolio options forward on one shard

Folder: this folder (`C:\Users\tukum\Downloads\viet-stonk`). Input: `_vnopt/shard-01.tsv` (10 items, tab-separated, header row, first column `id`). Output: `research/lanes/vnopt-s01.tsv`. Throwaway files go in `_vnopt/`. Today is 2026-12-08 (ICT, UTC+7).

Context: The owner built `vnq` (a PIT VN equity quant system, P0–P7 complete), but baseline C1 (ETF trend, +5.63% OOS) and C2 (momentum+low-vol, +3.34% OOS) both FAILED G0 against VN30 ETF (`E1VFVN30`, +17.22% OOS) and 5-fund blends. The owner is deciding whether to upgrade `vnq`, pivot to a core-satellite hybrid, or stop building and DCA into ETFs/VEOF. Constraints: **VND 100m–500m own account, spot equities/ETFs/funds, low weekly maintenance, zero or low data spend**. Other agents run the exact same rubric on the other shards; stay strictly on your shard.

Out of scope: every other shard, every other `vnopt-sNN.tsv`, editing any `src/` or `tests/` code, or running any OOS backtest.

## Task
For each row in `_vnopt/shard-01.tsv`, research concrete, evidence-backed facts (Vietnamese and English sources) and evaluate how viable this option is for a **VND 100m–500m VN own-account investor** trying to beat or prudently replace `E1VFVN30` + `VEOF`:
1. Check real costs/fees/TER/subscriptions (VND/yr or %/yr) and VN market constraints (T+2, 100-share lots, HOSE ±7% bands, 0.1% sale tax, 5% dividend tax, Circular 121).
2. Check documented historical/live performance, academic evidence, or realistic net edge after costs at VND 100m–500m scale.
3. Score on a 0–10 composite (`score_0_10`):
   - Net edge vs `E1VFVN30` + `VEOF` (0–4; cap at 1 if no independent evidence)
   - Feasibility at VND 100m–500m & low weekly effort (0–3)
   - Cost/data efficiency & Circular 121 legal safety (0–3)
4. Give a clear `verdict` (`PURSUE`, `HYBRID`, `BENCHMARK_ONLY`, `SKIP`) and concise 1-sentence `rationale` with the exact key figure/evidence.

## Output format
`research/lanes/vnopt-s01.tsv` is a UTF-8 TSV: header row, then one row per item, tab-separated, **no tabs or newlines inside any field**.
Required columns, in this exact order:
`id	label	url	date	pillar	annual_cost	evidence_metric	vn_fit_at_100_500m	score_0_10	verdict	rationale`

- `label` MUST be one of: `VERIFIED`, `PARTIAL`, `CLAIMED`, `NOT FOUND`, `UNVERIFIED`.
- `url` and `date` (YYYY-MM-DD or YYYY-MM) MUST be filled for every `VERIFIED` row (primary/independent source URL you actually checked).
- Never invent figures, returns, TERs, or URLs. `NOT FOUND` is an acceptable, honest value.

## Evidence & hard rules
1. Allowed sources: official fund factsheets, HOSE/HNX/VSDC/SSC/SBV pages, broker fee/API docs (TCBS, SSI, DNSE), peer-reviewed papers (arXiv, SSRN, ScienceDirect, AJEB, NEU), reputable financial press. Exclude forums, SEO listicles, anonymous blogs.
2. Do not paste raw HTML/JSON into terminal or files. Extract short fields cleanly.
3. Search budget: ~4–6 web searches per item max (`websearch` / `webfetch`). At budget, write what you verified and mark gaps `PARTIAL` or `NOT FOUND`.
4. UTF-8 for all files. Avoid dollar signs in shell text.

## Resume rule
Append one row per item as soon as it is done. If `research/lanes/vnopt-s01.tsv` already exists, read its `id`s first and skip them; never rewrite or reorder finished rows.

## Done when
Every `id` in `_vnopt/shard-01.tsv` has exactly one row in `research/lanes/vnopt-s01.tsv`, all 11 columns match the header, every `label` is valid, every `VERIFIED` row has a real `url` and `date`, and there are no duplicate `id`s or stray tabs/newlines. Verify with a short Python script before your last action.

## Last action (mandatory)
hc send t1bh "vnopt-s01 finished: N rows, file research/lanes/vnopt-s01.tsv"
