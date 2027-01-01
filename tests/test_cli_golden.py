"""Every command's help text and exit codes, as recorded before the command line was split into parts.

After a change that is meant to alter them: VNQ_GOLDEN=write python -m pytest tests/test_cli_golden.py
"""

import argparse
import json
import os
import sys
from pathlib import Path

import pytest

from vnq import cli

GOLDEN = Path(__file__).parent / "golden" / "cli" / "behaviour.json"
OOS = "--oos-start 2018-01-01 --oos-end 2018-06-30"
# One safe call per command, on an empty folder: each stops early, and none reaches the network.
CALLS = [
    "",
    "no-such-command",
    "archive --dry-run --sources no-such-source",
    "filings --since 2024-02-01 --until 2024-01-01",
    "filing-types --since 2024-01-01 --until 2024-12-31",
    "restore --from missing --to restored",
    "trial --strategy no_such --start 2017-01-01 --end 2017-12-31",
    "trial --strategy no_such --start 2017-01-01 --end 2017-12-31 --params [1]",
    "trial --strategy no_such --start 01/01/2017 --end 2017-12-31",
    f"g0 --strategy no_such --is-start 2017-01-01 --is-end 2017-12-31 {OOS} --cost vps",
    "report --from-json missing.json",
    "agents macro --date 2019-02-28",
    "agents research --strategy no_such --start 2017-01-01 --end 2017-12-31 --grid 5",
    "agents research --strategy no_such --start 2017-01-01 --end 2025-06-30 --grid [{}]",
    "paper propose --date 2019-02-28",
    "paper start --on 2017-01-03 --dry-run --check",
    "paper start --on 2017-01-03",
    "paper step --on 2017-01-09",
    "paper accept --day 2017-01-09 --reason x",
    "paper page",
    "paper health",
    "arena start --on 2017-01-02",
    "arena step",
    "approve list --date 2019-02-28",
    "approve serve --date 2019-02-28 --port x",
    "live readiness",
    "live submit --date 2019-02-28",
    "live halt --reason drill",
]


def _described(parser: argparse.ArgumentParser, path: str = "") -> dict[str, dict]:
    """Help text and every setting of a command and those below it; help alone leaves out most defaults."""
    settings = {a.dest: [str(a.default), getattr(a.type, "__name__", ""), a.required] for a in parser._actions}
    runs = getattr(parser.get_default("func"), "__name__", "")
    found = {path or "vnq": {"help": parser.format_help(), "settings": settings, "runs": runs}}
    for action in parser._actions:
        if isinstance(action, argparse._SubParsersAction):
            for name, child in action.choices.items():
                found |= _described(child, f"{path} {name}".strip())
    return found


@pytest.mark.skipif(sys.version_info[:2] != (3, 14), reason="argparse words its help differently per Python; CI runs 3.14")
def test_help_and_exit_codes_are_as_recorded(tmp_path, monkeypatch, capsys) -> None:
    monkeypatch.chdir(tmp_path)  # the default store, state and trial log paths are relative
    monkeypatch.setenv("COLUMNS", "100")
    monkeypatch.setenv("PYTHON_COLORS", "0")  # Python 3.14 colours its help
    for name in [n for n in os.environ if n.startswith(("TCBS", "SSI", "VNQ_", "LIVE_"))]:
        if name != "VNQ_GOLDEN":
            monkeypatch.delenv(name)
    seen: dict[str, object] = {"commands": _described(cli.build_parser())}
    for call in CALLS:
        try:
            code = cli.main(call.split())
        except SystemExit as stop:
            code = stop.code
        said = capsys.readouterr()
        text = (said.out + said.err).replace("\\", "/").replace(tmp_path.as_posix(), "<here>")
        text = text.replace("'", "")  # 3.14.2 and 3.14.11 quote the list of choices differently
        seen[call] = {"exit": code, "says": text}
    if os.environ.get("VNQ_GOLDEN") == "write":
        GOLDEN.parent.mkdir(parents=True, exist_ok=True)
        GOLDEN.write_text(json.dumps(seen, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        pytest.skip("golden file written")
    assert seen == json.loads(GOLDEN.read_text(encoding="utf-8"))
