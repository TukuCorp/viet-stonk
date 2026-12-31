import csv, re, sys
base = r"C:\Users\tukum\Downloads\viet-stonk"
shard = list(csv.DictReader(open(base + r"\_vnopt\shard-02.tsv", encoding="utf-8"), delimiter="\t"))
exp_header = ["id","label","url","date","pillar","annual_cost","evidence_metric","vn_fit_at_100_500m","score_0_10","verdict","rationale"]
raw = open(base + r"\research\lanes\vnopt-s02.tsv", encoding="utf-8").read()
lines = raw.strip().split("\n")
rows = list(csv.DictReader(open(base + r"\research\lanes\vnopt-s02.tsv", encoding="utf-8"), delimiter="\t"))
errs = []
assert lines[0].split("\t") == exp_header, "header mismatch"
ids = [r["id"] for r in rows]
if ids != [s["id"] for s in shard]: errs.append(f"id order/set mismatch: {ids}")
if len(set(ids)) != len(ids): errs.append("duplicate ids")
valid_labels = {"VERIFIED","PARTIAL","CLAIMED","NOT FOUND","UNVERIFIED"}
valid_verdicts = {"PURSUE","HYBRID","BENCHMARK_ONLY","SKIP"}
for r in rows:
    if None in r or any(v is None or v == "" for v in r.values()): errs.append(f"empty/extra col {r['id']}")
    if r["label"] not in valid_labels: errs.append(f"bad label {r['id']}")
    if r["verdict"] not in valid_verdicts: errs.append(f"bad verdict {r['id']}")
    try:
        s = float(r["score_0_10"]); assert 0 <= s <= 10
    except Exception: errs.append(f"bad score {r['id']}")
    if r["label"] == "VERIFIED" and not (r["url"].startswith("http") and re.match(r"^\d{4}(-\d{2}){1,2}$", r["date"])): errs.append(f"VERIFIED missing url/date {r['id']}")
    for k,v in r.items():
        if "\t" in v or "\n" in v: errs.append("stray tab/nl")
for i, line in enumerate(lines):
    if len(line.split("\t")) != 11: errs.append(f"line {i+1} has {len(line.split(chr(9)))} cols")
print("rows:", len(rows), "header OK, lines:", len(lines))
for r in rows: print(r["id"], r["label"], r["score_0_10"], r["verdict"])
print("ERRORS:", errs if errs else "none")
sys.exit(1 if errs else 0)
