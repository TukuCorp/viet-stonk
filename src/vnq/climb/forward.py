"""vnq.climb.forward: the 12-month paper run of the frozen champion.

State lives in one folder: run.json (what was frozen, and when) and weekly.jsonl
(append-only, one row per weekly step).
"""

import json
from pathlib import Path


def weekly_rows(state_dir: Path) -> list[dict]:
    path = Path(state_dir) / "weekly.jsonl"
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text("utf-8").splitlines() if line.strip()]


def paper_months(state_dir: Path) -> int:
    """Calendar months with at least one recorded weekly step."""
    return len({row["as_of"][:7] for row in weekly_rows(state_dir)})
