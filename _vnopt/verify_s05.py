import pathlib, re

root = pathlib.Path(__file__).resolve().parent.parent
shard = (root / "_vnopt/shard-05.tsv").read_text(encoding="utf-8").splitlines()
out = root / "research/lanes/vnopt-s05.tsv"
raw = out.read_bytes()
raw.decode("utf-8")  # raises if not UTF-8
text = raw.decode("utf-8")
lines = text.splitlines()
header = "id\tlabel\turl\tdate\tpillar\tannual_cost\tevidence_metric\tvn_fit_at_100_500m\tscore_0_10\tverdict\trationale"
assert lines[0] == header, repr(lines[0])
rows = [l.split("\t") for l in lines[1:] if l.strip()]
shard_ids = [l.split("\t")[0] for l in shard[1:] if l.strip()]
out_ids = [r[0] for r in rows]
assert len(rows) == len(shard_ids), (len(rows), len(shard_ids))
assert sorted(out_ids) == sorted(shard_ids), (out_ids, shard_ids)
assert len(set(out_ids)) == len(out_ids), "duplicate ids"
valid_labels = {"VERIFIED", "PARTIAL", "CLAIMED", "NOT FOUND", "UNVERIFIED"}
valid_verdicts = {"PURSUE", "HYBRID", "BENCHMARK_ONLY", "SKIP"}
for r in rows:
    assert len(r) == 11, (r[0], len(r))
    assert all(f.strip() for f in r), r[0]
    assert r[1] in valid_labels, (r[0], r[1])
    assert r[9] in valid_verdicts, (r[0], r[9])
    s = float(r[8]); assert 0 <= s <= 10, (r[0], s)
    if r[1] == "VERIFIED":
        assert r[2].startswith("http"), r[0]
        assert re.fullmatch(r"\d{4}(-\d{2}(-\d{2})?)?", r[3]), (r[0], r[3])
    assert "\t" not in r[10] and "\n" not in r[10]
print(f"OK: {len(rows)} rows, ids match shard, 11 cols each, labels/verdicts valid, VERIFIED rows have url+date")
for r in rows:
    print(r[0], "|", r[1], "|", r[8], r[9], "|", r[3])
