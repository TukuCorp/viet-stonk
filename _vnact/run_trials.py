"""Run c3 IS trials via vnq CLI with exact argv (avoids PowerShell quote mangling)."""

import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"C:\Users\tukum\Downloads\viet-stonk")
OUT = ROOT / "_vnact"

STEPS = [
    (
        "trial_ssi",
        [
            "vnq", "trial", "--strategy", "c3_quality_value",
            "--start", "2016-01-01", "--end", "2024-12-31",
            "--cost", "ssi", "--params", '{"top_n":50,"n_hold":20}',
        ],
    ),
    (
        "trial_tcbs",
        [
            "vnq", "trial", "--strategy", "c3_quality_value",
            "--start", "2016-01-01", "--end", "2024-12-31",
            "--cost", "tcbs", "--params", '{"top_n":50,"n_hold":20}',
        ],
    ),
    (
        "research_grid_tcbs",
        [
            "vnq", "agents", "research", "--strategy", "c3_quality_value",
            "--start", "2016-01-01", "--end", "2024-12-31",
            "--cost", "tcbs",
            "--grid", '{"top_n":[50],"n_hold":[10,20],"weighting":["equal","inverse_vol"]}',
        ],
    ),
]


def main() -> int:
    only = sys.argv[1] if len(sys.argv) > 1 else None
    codes = []
    for label, argv in STEPS:
        if only and only != label:
            continue
        log_path = OUT / (label + ".log")
        print(f"=== START {label} {time.strftime('%Y-%m-%dT%H:%M:%S%z')} ===", flush=True)
        print("CMD: " + " ".join(argv), flush=True)
        start = time.time()
        proc = subprocess.run(
            argv, cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8"
        )
        elapsed = time.time() - start
        text = proc.stdout + proc.stderr
        log_path.write_text(
            "CMD: " + " ".join(argv) + "\n" + text
            + f"\nEXIT={proc.returncode} ELAPSED_SEC={elapsed:.1f}\n",
            encoding="utf-8",
        )
        print(text, flush=True)
        print(f"=== END {label} exit={proc.returncode} elapsed_sec={elapsed:.1f} ===", flush=True)
        codes.append(proc.returncode)
    print(f"ALL_CODES={codes}")
    return 0 if all(c == 0 for c in codes) else 1


if __name__ == "__main__":
    raise SystemExit(main())
