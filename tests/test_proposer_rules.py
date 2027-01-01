"""climb/PROPOSER.md must name the market reads a candidate really has: no more and no fewer."""

import re
from pathlib import Path

from vnq.climb import _locked
from vnq.climb._process import READS
from vnq.market import Market


def test_the_listed_reads_are_the_ones_the_judge_answers() -> None:
    rules = (Path(__file__).parents[1] / "climb" / "PROPOSER.md").read_text("utf-8")
    listed = set(re.findall(r"^- `market\.(\w+)\(", rules, re.M))
    offered = {name for name in vars(_locked.Market) if not name.startswith("_")}
    assert listed == offered == READS
    assert all(callable(getattr(Market, name, None)) for name in listed)
