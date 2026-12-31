import csv, pathlib, re
base = pathlib.Path(r"C:\Users\tukum\Downloads\viet-stonk")
shard = list(csv.DictReader((base/"_vnopt/shard-01.tsv").open(encoding="utf-8"), delimiter="\t"))
out_path = base/"research/lanes/vnopt-s01.tsv"
raw = out_path.read_bytes()
text = raw.decode("utf-8")
lines = text.splitlines()
header = "id\tlabel\turl\tdate\tpillar\tannual_cost\tevidence_metric\tvn_fit_at_100_500m\tscore_0_10\tverdict\trationale"
assert lines[0] == header, f"header mismatch: {lines[0]!r}"
rows = list(csv.DictReader(text.splitlines(), delimiter="\t"))
print("rows:", len(rows))
assert len(rows) == len(shard) == 10
shard_ids = [r["id"] for r in shard]
out_ids = [r["id"] for r in rows]
assert out_ids == shard_ids, (out_ids, shard_ids)
assert len(set(out_ids)) == 10
valid_labels = {"VERIFIED","PARTIAL","CLAIMED","NOT FOUND","UNVERIFIED"}
valid_verdicts = {"PURSUE","HYBRID","BENCHMARK_ONLY","SKIP"}
for r in rows:
    assert None not in r.values(), r
    assert len(r) == 11, r
    parts = text.splitlines()[1+out_ids.index(r["id"])].split("\t")
    assert len(parts) == 11, (r["id"], len(parts))
    assert r["label"] in valid_labels, r
    assert r["verdict"] in valid_verdicts, r
    assert r["pillar"] == "Pillar1_Alpha", r
    s = float(r["score_0_10"]); assert 0 <= s <= 10, r
    if r["label"] == "VERIFIED":
        assert r["url"].startswith("http") and re.fullmatch(r"\d{4}(-\d{2}(-\d{2})?)?", r["date"]), r
    for k,v in r.items():
        assert "\t" not in v and "\n" not in v
for name, r in zip(shard_ids, rows):
    print(r["id"], r["label"], r["score_0_10"], r["verdict"], "|", r["date"] or "(no date)", "|", r["url"][:70])
print("ALL CHECKS PASS: 10 rows, 11 cols, ids match shard in order, labels/verdicts valid, VERIFIED rows have url+date, no stray tabs/newlines")
print("UTF-8 OK, bytes:", len(raw))
