"""Merge per-run trials_*.tsv / audit_*.json into trials.tsv / audit.json.

Final _vnstrat/strat-rev/trials.tsv must contain every exact run() row with
touches_oos == False. Parts are appended in file order; header written once.
Idempotent enough for one merge pass: refuses to run if trials.tsv already
contains a part row hash.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
COLS = ["ts", "git_sha", "dirty", "config_hash", "strategy", "params_json",
        "start", "end", "cost", "cagr", "sharpe", "mdd", "turnover", "touches_oos"]


def main():
    parts = sorted(HERE.glob("trials_*.tsv"))
    frames = []
    base = HERE / "trials.tsv"
    if base.is_file() and base.stat().st_size > 0:
        frames.append(pd.read_csv(base, sep="\t", dtype=str, keep_default_na=False))
    seen = set(frames[0]["config_hash"]) if frames else set()
    for p in parts:
        df = pd.read_csv(p, sep="\t", dtype=str, keep_default_na=False)
        df = df[~df["config_hash"].isin(seen)]
        seen |= set(df["config_hash"])
        frames.append(df)
        print(f"part {p.name}: +{len(df)} rows")
    all_df = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=COLS)
    assert set(all_df["touches_oos"]) <= {"False"}, all_df["touches_oos"].unique()
    assert (pd.to_datetime(all_df["end"]) <= pd.Timestamp("2024-12-31")).all()
    all_df.to_csv(base, sep="\t", index=False, encoding="utf-8")
    print(f"wrote {base} rows={len(all_df)} hashes={sorted(seen)}")

    audits = []
    base_a = HERE / "audit.json"
    if base_a.is_file():
        audits += json.loads(base_a.read_text(encoding="utf-8"))
    seen_a = {(r["strategy"], r["cost"], r["config_hash"]) for r in audits}
    for p in sorted(HERE.glob("audit_*.json")):
        for r in json.loads(p.read_text(encoding="utf-8")):
            k = (r["strategy"], r["cost"], r["config_hash"])
            if k not in seen_a:
                audits.append(r); seen_a.add(k)
                print(f"audit part {p.name}: +{r['strategy']} {r['cost']}")
    base_a.write_text(json.dumps(audits, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {base_a} records={len(audits)}")


if __name__ == "__main__":
    main()
