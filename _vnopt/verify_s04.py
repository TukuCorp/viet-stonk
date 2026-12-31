import csv, re, pathlib
root = pathlib.Path(__file__).parent.parent
inp = list(csv.DictReader((root/"_vnopt"/"shard-04.tsv").open(encoding="utf-8"), delimiter="\t"))
raw = (root/"research/lanes/vnopt-s04.tsv").read_text(encoding="utf-8")
lines = raw.strip().split("\n")
header = "id\tlabel\turl\tdate\tpillar\taannual_cost".replace("aannual","annual") + "\tevidence_metric\tvn_fit_at_100_500m\tscore_0_10\tverdict\trationale"
assert lines[0] == header, f"header mismatch: {lines[0]!r}"
rows = list(csv.DictReader(raw.splitlines(), delimiter="\t"))
assert len(lines) == 1 + len(inp), f"line count {len(lines)} vs {len(inp)}"
assert all(len(ln.split("\t")) == 11 for ln in lines), "column count"
ids_in = [r["id"] for r in inp]; ids_out = [r["id"] for r in rows]
assert ids_out == ids_in, (ids_out, ids_in)
assert len(set(ids_out)) == len(ids_out), "duplicate ids"
labels = {"VERIFIED","PARTIAL","CLAIMED","NOT FOUND","UNVERIFIED"}
verdicts = {"PURSUE","HYBRID","BENCHMARK_ONLY","SKIP"}
pillars = {r["id"]: r["pillar"] for r in inp}
for r in rows:
    assert r["label"] in labels, r
    assert r["verdict"] in verdicts, r
    assert 0 <= float(r["score_0_10"]) <= 10, r
    assert r["pillar"] == pillars[r["id"]], r
    assert all(v.strip() for v in r.values()), f"blank field {r['id']}"
    assert "$" not in "\t".join(r.values()), r["id"]
    if r["label"] == "VERIFIED":
        assert r["url"].startswith("http") and re.fullmatch(r"\d{4}-\d{2}(-\d{2})?", r["date"]), r
print(f"OK: {len(rows)} rows, 11 cols, ids={ids_out}")
for r in rows: print(r["id"], r["label"], r["score_0_10"], r["verdict"])
