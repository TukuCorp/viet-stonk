"""Hill-climb: propose one change, judge it, keep it or revert, tell the next proposal why.

Two arms share the judge, the acceptance rule and the budget:
  agent   an OpenCode model writes a new candidate.py from the champion and history
  random  the seed's numbers are mutated at random (shows whether the agent adds anything)

A better score only counts if it also beats 95% of random portfolios. `--gate` puts
the current champion through every proof (random, deflated Sharpe, neighbours) and stops.

State lives in climb/<arm>/: ledger.jsonl, champion.py, gate.json.
"""

import argparse
import json
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

import numpy as np

from vnq import climb
from vnq.store import Store

HERE = Path("climb")
RANGES = {
    "top_n": (30, 150), "n_hold": (5, 30), "keep_rank": (5, 60), "mom_days": (20, 250),
    "skip_days": (0, 25), "vol_days": (20, 250), "vol_weight": (0.0, 1.0),
    "gate_days": (20, 250), "gate_cash": (0.0, 1.0), "max_weight": (0.05, 0.25),
}


def history_md(rows: list[dict]) -> str:
    if not rows:
        return "Nothing tried yet.\n"
    out = ["| # | result | score | CAGR | hurdle CAGR | drawdown | turnover | idea |", "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        s = r.get("score") or {}
        out.append(
            f"| {r['i']} | {r['result']} | {s.get('score', '')} | {s.get('cagr', '')} | {s.get('hurdle_cagr', '')} "
            f"| {s.get('mdd', '')} | {s.get('turnover', '')} | {r['idea'][:300]} {r.get('error', '')[:200]} |"
        )
    kept = [r for r in rows if r["result"] == "kept"]
    if kept:
        out += ["", f"Champion's yearly log return above the hurdle: {kept[-1]['score']['yearly_excess']}"]
    return "\n".join(out) + "\n"


def propose_agent(model: str, champion: str, rows: list[dict], timeout: int) -> str:
    # A scratch folder outside the repo: the proposer sees the brief, champion and history only.
    with tempfile.TemporaryDirectory(prefix="climb_", ignore_cleanup_errors=True) as tmp:  # OpenCode lingers on Windows
        folder = Path(tmp)
        shutil.copy(HERE / "PROPOSER.md", folder / "BRIEF.md")
        (folder / "champion.py").write_text(champion, encoding="utf-8")
        (folder / "history.md").write_text(history_md(rows), encoding="utf-8")
        prompt = "Read BRIEF.md, champion.py and history.md, then write candidate.py as BRIEF.md says. Stop after writing it."
        subprocess.run(
            [shutil.which("opencode"), "run", "-m", model, "--auto", prompt],
            cwd=folder, timeout=timeout, capture_output=True, check=False, stdin=subprocess.DEVNULL,
        )
        path = folder / "candidate.py"
        return path.read_text(encoding="utf-8") if path.is_file() else ""


def propose_random(champion_params: dict, rng) -> dict:
    params = dict(champion_params)
    for key in rng.choice(list(RANGES), size=int(rng.integers(1, 4)), replace=False):
        low, high = RANGES[key]
        value = rng.uniform(low, high)
        params[str(key)] = int(round(value)) if isinstance(low, int) else round(float(value), 3)
    return params


def idea_of(source: str) -> str:
    match = re.search(r'"""(.*?)"""', source, re.S)
    return " ".join(match.group(1).split()) if match else ""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arm", choices=["agent", "random"])
    parser.add_argument("--iterations", type=int, default=3)
    parser.add_argument("--patience", type=int, default=15)
    parser.add_argument("--root", default="data/honest")
    parser.add_argument("--model", default="opencode-go/deepseek-v4.1-flash")
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("--gate", action="store_true", help="prove the champion instead of climbing")
    args = parser.parse_args()

    state = HERE / args.arm
    (state / "candidates").mkdir(parents=True, exist_ok=True)
    ledger = state / "ledger.jsonl"
    rows = [json.loads(line) for line in ledger.read_text("utf-8").splitlines()] if ledger.is_file() else []
    fingerprint = climb.judge_fingerprint()
    judge = climb.Judge(Store(Path(args.root)), climb.CLIMB, Path("trials.tsv"))
    seed = (HERE / "seed.py").read_text("utf-8")

    def record(i, result, idea, score=None, error="", params=None, seconds=0.0):
        row = {"i": i, "result": result, "idea": idea, "score": score, "error": error, "params": params, "seconds": round(seconds)}
        rows.append(row)
        with ledger.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row) + "\n")
        s = score or {}
        print(f"{args.arm} #{i} {result} score={s.get('score')} cagr={s.get('cagr')} mdd={s.get('mdd')} {idea[:110]} {error[:160]}", flush=True)

    if args.gate:
        kept = [r for r in rows if r["result"] == "kept"][-1]
        verdict = judge.gate((state / "champion.py").read_text("utf-8"), kept.get("params"))
        (state / "gate.json").write_text(json.dumps({"i": kept["i"], **verdict}, indent=1), encoding="utf-8")
        print(json.dumps(verdict, indent=1))
        return 0 if verdict["passed"] else 1

    if not rows:
        score, _ = judge.run(seed)
        (state / "champion.py").write_text(seed, encoding="utf-8")
        record(0, "kept", idea_of(seed), score.as_dict())
    done = len(rows)
    for i in range(done, done + args.iterations):
        kept = [r for r in rows if r["result"] == "kept"][-1]
        if i - kept["i"] > args.patience:
            print(f"stopping: {args.patience} tries without a gain")
            break
        start = time.time()
        champion = (state / "champion.py").read_text("utf-8")
        params, source = kept.get("params"), champion
        try:
            if args.arm == "agent":
                source = propose_agent(args.model, champion, rows, args.timeout)
                if not source or source == champion:
                    raise climb.Rejected("no new candidate.py written")
            else:
                base = params or climb.load_candidate(seed).DEFAULTS
                params = propose_random(base, np.random.default_rng([7, i]))
            if climb.judge_fingerprint() != fingerprint:
                raise SystemExit("the judge changed during the run: stopping")
            score, result = judge.run(source, params)
            better = score.score >= kept["score"]["score"] + climb.MIN_GAIN
            beats = judge.random_percentile(result) if better else None
        except SystemExit:
            raise
        except Exception as exc:  # a bad candidate is a result, not a crash
            record(i, "rejected", idea_of(source), error=f"{type(exc).__name__}: {exc}", params=params, seconds=time.time() - start)
            continue
        finally:
            (state / "candidates" / f"{i:03d}.py").write_text(source, encoding="utf-8")
        note = ""
        if better and beats < climb.MIN_RANDOM_PCT:
            better, note = False, f"score rose but beats only {beats:.0%} of random portfolios"
        if better:
            (state / "champion.py").write_text(source, encoding="utf-8")
        idea = idea_of(source) if args.arm == "agent" else json.dumps(params)
        record(i, "kept" if better else "reverted", idea, score.as_dict(), error=note, params=params, seconds=time.time() - start)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
